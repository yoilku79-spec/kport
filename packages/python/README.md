# kport-mcp

**KPort** ([kport.ai](https://kport.ai)) — Korea tools for AI agents, as an MCP server. 900+ tools: Korean weather and
air quality, buses and trains, hospitals/pharmacies/ER, apartment transaction prices, Korean salary·severance·tax
calculators, business-number checks, official English addresses, romanization, lunar calendar, and a directory of
Korean official services and APIs. Free, **no API key, no sign-up**.

This package is a tiny stdio bridge (standard library only) to the hosted server `https://kport.ai/mcp`.
If your client supports remote MCP, you can also connect to that URL directly.

## Use with an MCP client

```json
{ "mcpServers": { "kport": { "command": "uvx", "args": ["kport-mcp"] } } }
```
or after `pip install kport-mcp`:
```json
{ "mcpServers": { "kport": { "command": "kport-mcp" } } }
```

Claude Code: `claude mcp add kport -- uvx kport-mcp`

## Command line

```bash
kport-mcp list                          # all tools
kport-mcp call weather place=부산
kport-mcp call salary amount=50000000   # 연봉 실수령액
kport-mcp call romanize text=홍길동 mode=name
kport-mcp call korean_age birth=1990-05-17
```

## 한국어

케이포트는 AI 에이전트를 위한 한국 포털입니다. 날씨·미세먼지, 버스·열차, 병원·약국·응급실, 아파트 실거래가,
연봉 실수령액·퇴직금·세금 계산, 사업자번호 확인, 영문 주소, 음력 등 900개가 넘는 도구를 키 없이 씁니다.

Inputs are not stored ([privacy](https://kport.ai/privacy)). Issues: https://github.com/yoilku79-spec/kport/issues

<!-- mcp-name: ai.kport/kport -->
