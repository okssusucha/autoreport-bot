# autoreport-bot

**EN** | [JA](#ja)

Automated LLM-powered report bot: ingest data from CSV/JSON/HTTP sources, summarize with an LLM (OpenAI-compatible), and deliver formatted reports to **Slack** and/or **Discord** on a schedule.

Portfolio piece demonstrating Python business-process automation: connector pattern, LLM summarization, Slack Block Kit rendering, offline dry-run, and CI/CD.

---

## Use Cases

- **Daily standup digest** — Pull task data from a CSV or project API, summarize status, post to Slack every morning.
- **KPI report** — Aggregate metrics from an HTTP endpoint, highlight trends, deliver to a Discord channel.
- **Sprint review digest** — Summarize GitHub issues or RSS feed items into action-oriented bullet points.

---

## Architecture

```
Sources (CSV / JSON / HTTP)
        │
        ▼
  Connectors          (src/autoreport_bot/connectors/)
        │
        ▼
  Normalizer          (DataRecord list)
        │
        ▼
  Summarizer          (LLMClient → OpenAI API, or ExtractiveSummarizer offline)
        │
        ▼
  Renderers           (Slack Block Kit JSON  +  plain Markdown)
        │
        ▼
  Notifiers           (SlackNotifier / DiscordNotifier / DryRunNotifier)
        │
        ▼
  Delivery            (Incoming Webhook POST)
```

Adding a new source (e.g., GitHub Issues, RSS) means adding one `BaseConnector` subclass and registering it in `pipeline.py`.

---

## Quickstart

### Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (`pip install uv` or `brew install uv`)

### Install

```bash
git clone https://github.com/okssusucha/autoreport-bot
cd autoreport-bot
uv sync --extra dev
```

### Dry run (no API keys or webhooks needed)

```bash
uv run autoreport-bot run --dry-run --config examples/config.yaml
```

This prints a fully rendered report to stdout using the offline extractive summarizer.

### Production run

Set environment variables, then run:

```bash
export OPENAI_API_KEY=sk-...
export SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
export DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...

uv run autoreport-bot run --config examples/config.yaml
```

### Scheduled run (weekdays at 09:00 UTC)

```bash
uv run autoreport-bot schedule --config examples/config.yaml
```

---

## Config Format

```yaml
report_title: "Daily Standup Digest"

sources:
  - name: team-tasks       # display name
    type: csv              # csv | json | http
    path: examples/sample_data.csv

  - name: metrics-api
    type: http
    url: https://api.example.com/metrics
    headers:
      Authorization: "Bearer ${API_TOKEN}"

channels:
  - name: slack-daily
    type: slack            # slack | discord
    webhook_env: SLACK_WEBHOOK_URL   # env var name holding the webhook URL

llm:
  base_url: https://api.openai.com/v1
  model: gpt-4o-mini
  api_key_env: OPENAI_API_KEY
  max_tokens: 600
  temperature: 0.2
  prompt_template: |
    Summarize the following data into a concise report...
    {data}

schedule:
  cron: "0 9 * * 1-5"    # standard cron: min hour dom month dow
  timezone: UTC
```

### Setting Slack / Discord webhook env vars

```bash
# Slack Incoming Webhook (create at https://api.slack.com/apps → Incoming Webhooks)
export SLACK_WEBHOOK_URL=https://hooks.slack.com/services/T.../B.../...

# Discord Webhook (Server Settings → Integrations → Webhooks)
export DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/1234567890/...
```

---

## Demo Output

```
─────────────────── DRY RUN — Report Preview ───────────────────

# Daily Standup Digest
_Generated: 2024-12-01 09:00 UTC_

## Highlights
- task: Deploy backend v1.2 | owner: Alice | status: done | priority: high
- task: Fix login bug #341 | owner: Bob | status: done | priority: high
- task: Write API documentation | owner: Carol | status: in-progress | priority: medium
- metric: Deployments today | value: 3 | trend: up
- metric: Open incidents | value: 0 | trend: stable
- metric: Test coverage | value: 87% | trend: up

## Action Items
- [ ] [team-tasks] pending
```

---

## Running Tests

```bash
uv run pytest          # all tests, no network or API keys needed
uv run ruff check src/ tests/
```

---

## Docker

```bash
docker build -t autoreport-bot .
docker run --rm \
  -e OPENAI_API_KEY=sk-... \
  -e SLACK_WEBHOOK_URL=https://hooks.slack.com/... \
  -v $(pwd)/examples:/config \
  autoreport-bot
```

---

## License

MIT — see [LICENSE](LICENSE).

---

<a name="ja"></a>

# autoreport-bot (日本語)

LLMを活用した自動レポートBot。CSV / JSON / HTTPエンドポイントからデータを取得し、OpenAI互換のLLMで要約して **Slack** や **Discord** にスケジュール配信します。

---

## ユースケース

- **デイリースタンドアップダイジェスト** — タスクデータをCSVやプロジェクト管理APIから取得し、毎朝Slackに投稿。
- **KPIレポート** — HTTPエンドポイントからメトリクスを集約し、トレンドをハイライトしてDiscordに配信。
- **スプリントレビューダイジェスト** — GitHub IssuesやRSSフィードをアクション指向の箇条書きに要約。

---

## アーキテクチャ

```
データソース (CSV / JSON / HTTP)
        │
        ▼
  コネクタ          (connectors/)
        │
        ▼
  ノーマライザー    (DataRecord リスト)
        │
        ▼
  サマライザー      (LLMClient → OpenAI API、またはオフライン抽出型)
        │
        ▼
  レンダラー        (Slack Block Kit JSON + プレーンMarkdown)
        │
        ▼
  ノティファイヤー  (Slack / Discord / ドライラン stdout)
```

---

## クイックスタート

```bash
git clone https://github.com/okssusucha/autoreport-bot
cd autoreport-bot
uv sync --extra dev

# APIキー・Webhookなしでオフライン動作確認
uv run autoreport-bot run --dry-run --config examples/config.yaml
```

---

## 環境変数の設定

```bash
# Slack Incoming Webhook
export SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...

# Discord Webhook
export DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/...

# LLM（省略時はオフライン抽出型にフォールバック）
export OPENAI_API_KEY=sk-...
```

---

## テスト実行

```bash
uv run pytest       # ネットワーク・APIキー不要
uv run ruff check src/ tests/
```

---

## ライセンス

MIT — [LICENSE](LICENSE) 参照。
