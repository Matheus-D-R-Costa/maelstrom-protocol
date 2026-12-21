# Deploy na OCI Always Free — Hyperliquid Forward Shadow (v4)

Guia operacional passo a passo para rodar `tools/hyperliquid/forward_shadow.py` 24/7 em modo **somente leitura** (zero chave de trading, zero ordem, zero capital, OPEX R$ 0) sobre a [watchlist v4 congelada](2026-12-18-hyperliquid-shadow-watchlist-v4.json) (`10 Principal × 10 Controle`, SHA-256 `44492a02faf4437477bf402421bb85fa5188cf7e959d1f339ef7a5568cc9f704`).

---

## Pré-requisitos
- Máquina local com a chave SSH privada da OCI (ex.: `~/.ssh/oci_key.key`).
- VM OCI Always Free (Ubuntu `ubuntu@IP_DA_OCI` ou Oracle Linux `opc@IP_DA_OCI`) com Python 3.10+ e acesso de saída HTTPS (`api.hyperliquid.xyz`).
- Ajuste `SSH_KEY`, `OCI_USER` e `OCI_IP` nos comandos abaixo para os valores reais da sua VM.

---

## 1. Enviar os arquivos para a OCI (rodar na sua máquina local)

```bash
export SSH_KEY="$HOME/.ssh/sua-chave-oci.key"
export OCI_USER="ubuntu"          # troque para "opc" se for Oracle Linux
export OCI_IP="SEU_IP_DA_OCI"

chmod 400 "$SSH_KEY"

# Envia apenas o código da Hyperliquid e a watchlist v4 congelada
rsync -avz --relative \
  -e "ssh -i $SSH_KEY" \
  tools/hyperliquid/ \
  maelstrom-docs/plans/2026-12-18-hyperliquid-shadow-watchlist-v4.json \
  "${OCI_USER}@${OCI_IP}:~/maelstrom/"
```

---

## 2. Preparar o ambiente na OCI (rodar dentro da VM via SSH)

```bash
ssh -i "$SSH_KEY" "${OCI_USER}@${OCI_IP}"
```

Dentro da OCI:
```bash
cd ~/maelstrom

# Conferir Python 3 e instalar requests (única dependência externa)
python3 --version
python3 -c "import requests" 2>/dev/null || {
  python3 -m pip install --user requests || sudo apt-get update && sudo apt-get install -y python3-requests
}

# Criar pasta de saída
mkdir -p maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live

# Smoke test rápido de 1 rodada (~20 s) para confirmar conexão e parsing antes de ligar o serviço
python3 -u -m tools.hyperliquid.forward_shadow run \
  --watchlist maelstrom-docs/plans/2026-12-18-hyperliquid-shadow-watchlist-v4.json \
  --out-dir maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live \
  --max-rounds 1
```

Se terminar sem erro e criar `state.json` + `events-YYYY-MM-DD.jsonl` na pasta de saída, siga para o passo 3.

---

## 3. Configurar serviço `systemd` 24/7 (reinício automático + retomada segura)

O script salva `state.json` (cursor, livros e últimos 5.000 `tid` vistos) a cada rodada, então reinícios retomam sem duplicar sinais.

```bash
OCI_USER="$(whoami)"
WORKDIR="$HOME/maelstrom"
PYTHON_BIN="$(which python3)"

sudo tee /etc/systemd/system/maelstrom-shadow.service > /dev/null <<EOF
[Unit]
Description=Maelstrom Hyperliquid Forward Shadow v4 (Read-Only)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=${OCI_USER}
WorkingDirectory=${WORKDIR}
ExecStart=${PYTHON_BIN} -u -m tools.hyperliquid.forward_shadow run --watchlist maelstrom-docs/plans/2026-12-18-hyperliquid-shadow-watchlist-v4.json --out-dir maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live
Restart=always
RestartSec=15

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now maelstrom-shadow
sudo systemctl status maelstrom-shadow --no-pager
```

---

## 4. Acompanhar logs e placar ao vivo (sem parar o serviço)

```bash
# Status e logs em tempo real (Ctrl+C sai apenas do log, não para o serviço)
sudo systemctl status maelstrom-shadow --no-pager
journalctl -u maelstrom-shadow -n 50 -f

# Ver o placar consolidado (Principal × Controle × Buy-and-Hold BTC/ETH)
cd ~/maelstrom && python3 -m tools.hyperliquid.forward_shadow summary \
  --watchlist maelstrom-docs/plans/2026-12-18-hyperliquid-shadow-watchlist-v4.json \
  --out-dir maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live
```

---

## 5. Trazer os logs de volta para a sua máquina (backup / auditoria final)

Rodar na sua máquina local periodicamente ou ao final dos 14–30 dias:

```bash
rsync -avz \
  -e "ssh -i $SSH_KEY" \
  "${OCI_USER}@${OCI_IP}:~/maelstrom/maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live/" \
  maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live/
```

---

## 6. Parar e desativar o serviço ao final do período (14–30 dias)

Dentro da OCI:
```bash
sudo systemctl disable --now maelstrom-shadow
```

---

## Disciplina do experimento
- **Não alterar** a watchlist v4 (`SHA-256 44492a02…`) nem a watchlist v5b (`SHA-256 847387df…`) nem os parâmetros dos simuladores durante os 14–30 dias de observação.
- **Isolamento total entre v4 e v5b:** a **v4** roda intacta em `~/maelstrom` (`maelstrom-shadow.service`) e a **v5b** roda isolada em `~/maelstrom-v5` (`maelstrom-shadow-v5.service`), compartilhando o limite de `1.200` peso/min do IP (~804/min na v4 + ~96–110/min na v5b em regime, teto duro de 220/min na v5b).
- **Somente leitura:** nenhum dos serviços usa chaves da Hyperliquid, envia ordens ou libera capital; D-007/D-009 permanecem intactos.

---

## 7. Referência rápida de comandos (PowerShell — `v4` e `v5b` em paralelo na OCI)

Substitua `$KEY`, `$PORT` e `$HOST_OCI` se necessário (ex.: `$KEY = "$HOME\Documents\llm-infinita.key"`, `$PORT = 42918`, `$HOST_OCI = "ubuntu@llm-infinita.duckdns.org"`):

```powershell
$KEY = "$HOME\Documents\llm-infinita.key"
$PORT = 42918
$HOST_OCI = "ubuntu@llm-infinita.duckdns.org"

# 1. Status dos dois serviços lado a lado (v4 + v5b)
ssh -i $KEY -p $PORT $HOST_OCI "sudo systemctl status maelstrom-shadow maelstrom-shadow-v5 --no-pager"

# 2. Placar consolidado da v4 (8 livros: 1x/2x x 3s/5s)
ssh -i $KEY -p $PORT $HOST_OCI "cd ~/maelstrom && python3 -m tools.hyperliquid.forward_shadow summary --watchlist maelstrom-docs/plans/2026-12-18-hyperliquid-shadow-watchlist-v4.json --out-dir maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live"

# 3. Placar consolidado da v5b (12 livros: 1x_stop, 1x_mirror, 2x_stop x 3s/5s + skips da guarda)
ssh -i $KEY -p $PORT $HOST_OCI "cd ~/maelstrom-v5 && python3 -m tools.hyperliquid.forward_shadow summary --watchlist maelstrom-docs/plans/2026-12-20-hyperliquid-shadow-watchlist-v5b.json --out-dir maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live-v5b"

# 4. Logs do systemd (últimas 50 linhas ou tempo real com -f)
ssh -i $KEY -p $PORT $HOST_OCI "journalctl -u maelstrom-shadow -u maelstrom-shadow-v5 -n 50 --no-pager"
ssh -i $KEY -p $PORT $HOST_OCI "journalctl -u maelstrom-shadow-v5 -f"

# 5. Últimos eventos gravados (.jsonl) e posições abertas (state.json) na v5b
ssh -i $KEY -p $PORT $HOST_OCI "tail -n 20 ~/maelstrom-v5/maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live-v5b/events-*.jsonl"
ssh -i $KEY -p $PORT $HOST_OCI "cat ~/maelstrom-v5/maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live-v5b/state.json"

# 6. Backup dos logs de v4 e v5b para a máquina local
New-Item -ItemType Directory -Force -Path "maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live", "maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live-v5b" | Out-Null
scp -P $PORT -i $KEY "${HOST_OCI}:~/maelstrom/maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live/*" maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live/
scp -P $PORT -i $KEY "${HOST_OCI}:~/maelstrom-v5/maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live-v5b/*" maelstrom-docs/raw/processed/hyperliquid-forward-shadow-live-v5b/

# 7. Parar os serviços ao final dos 14–30 dias
# ssh -i $KEY -p $PORT $HOST_OCI "sudo systemctl disable --now maelstrom-shadow maelstrom-shadow-v5"
```
