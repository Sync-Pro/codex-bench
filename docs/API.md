# API Documentation

## Create Run
`POST /api/runs`
```json
{
  "model_targets": [{"name":"ChatGPT-Web","platform":"chatgpt","url":"https://chat.openai.com","selectors":{}}],
  "config": {"limit": 24, "parallelism": 3, "randomize": true}
}
```

## Export
- JSON: `GET /api/runs/{id}/export/json`
- CSV: `GET /api/runs/{id}/export/csv`

## Leaderboard
`GET /api/leaderboard`
