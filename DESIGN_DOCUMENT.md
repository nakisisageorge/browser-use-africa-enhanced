# DESIGN_DOCUMENT.md

# browser-use-africa-enhanced - Design Document

## 1. Original Architecture

### 1.1 browser-use (Original)

The original browser-use project is a stealth browser automation framework for AI agents with the following architecture:

```
┌─────────────────────────────────────────────────────────────┐
│                      User / AI Agent                        │
└─────────────────────────────┬───────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    browser-use Core                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │  Agent   │  │ Browser  │  │   CLI    │  │   REPL   │    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
│         │           │            │            │              │
│         └───────────┼────────────┼────────────┘              │
│                     ▼            ▼                           │
│            ┌──────────────────────────┐                     │
│            │      Browser Layer       │                     │
│            │  ┌──────┐ ┌──────┐       │                     │
│            │  │Playw.│ │ CDP  │       │                     │
│            │  │      │ │      │       │                     │
│            │  └──────┘ └──────┘       │                     │
│            └──────────────────────────┘                     │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 Key Original Components

- **Agent**: LLM-driven task execution with step planning
- **Browser**: Playwright-based browser automation with CDP support
- **LLM Integration**: OpenAI, Anthropic, local models via Pydantic AI
- **Skills**: Plugin system for agent capabilities
- **MCP**: Basic stdio MCP server
- **Telemetry**: Anonymous usage statistics
- **Stealth**: Browser fingerprint evasion (97.6% on Stealth Bench V2)

## 2. Problems Identified

### 2.1 Missing African Context
- No pre-built connectors for African payment systems
- No government service automation
- No telco USSD simulation
- No African e-commerce integration
- No mobile money billing support

### 2.2 Missing Portfolio Standards
- No benchmark regression detection
- No interactive architecture visualization
- No comprehensive documentation suite
- No enhanced CI/CD with security scanning
- No African domain extensions

### 2.3 MCP Limitations
- Only basic CLI MCP server
- No tools, resources, or prompts for African automation
- No stdio/HTTP/SSE transport options

## 3. Proposed Architecture

### 3.1 Enhanced Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        User / AI Agent                              │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    browser-use-africa-enhanced Core                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │  Agent   │  │ Browser  │  │   CLI    │  │   REPL   │          │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘          │
│         │           │            │            │                    │
│         └───────────┼────────────┼────────────┘                    │
│                     ▼            ▼                                 │
│            ┌──────────────────────────────────────┐               │
│            │         African Connectors           │               │
│            │  ┌────────┐ ┌──────┐ ┌────────────┐ │               │
│            │  │Mobile $│ │Bank  │ │ Government │ │               │
│            │  │ Money  │ │      │ │   (5)      │ │               │
│            │  │ (8)    │ │ (8)  │ └────────────┘ │               │
│            │  └────────┘ └──────┘ ┌────────────┐ │               │
│            │                        │ E-commerce │ │               │
│            │                        │   (5)      │ │               │
│            │                        └────────────┘ │               │
│            │                        ┌────────────┐ │               │
│            │                        │   Telco    │ │               │
│            │                        │  USSD (4)  │ │               │
│            │                        └────────────┘ │               │
│            └──────────────────────────────────────┘               │
│                           │                                       │
│              ┌────────────┼────────────┐                          │
│              ▼            ▼            ▼                          │
│       ┌───────────┐ ┌───────────┐ ┌───────────┐                 │
│       │   MCP     │ │ Benchmark │ │  Audit    │                 │
│       │  Server   │ │  Regress. │ │   Log     │                 │
│       │  (8 tools)│ │  (7 cat)  │ │           │                 │
│       └───────────┘ └───────────┘ └───────────┘                 │
└─────────────────────────────────────────────────────────────────────┘
```

### 3.2 New Components

#### 3.2.1 African Connectors (`browser_use/connectors/african/`)
- **Base Class**: `AfricanConnector` with auth, retry, navigation, extraction
- **Mobile Money**: 8 providers (M-Pesa, MTN MoMo, Airtel, Orange, Flutterwave, Paystack, Wave, EcoCash)
- **Banking**: 8 banks (Equity, KCB, Absa, Stanbic, Standard, GTBank, Access, Zenith)
- **Government**: 5 portals (eCitizen KE, NIN NG, Ghana.gov, Irembo RW, Home Affairs ZA)
- **E-commerce**: 5 platforms (Jumia, Kilimall, Takealot, Konga, Jumia NG)
- **Telco USSD**: 4 operators (Safaricom *100#, MTN *170#, Airtel *185#, Orange *126#)

#### 3.2.2 Enhanced MCP Server (`browser_use/mcp/african_mcp_server.py`)
- **8 Tools**: Mobile money balance, banking transfer, government lookup, USSD simulator, e-commerce price check, telco airtime, identity verification, benchmark regression
- **5 Resources**: Connector listings for each category
- **4 Prompts**: Fintech automation, compliance check, USSD testing, benchmark suite
- **Transports**: stdio (primary), HTTP/SSE (extensible)

#### 3.2.3 Benchmark Regression Detection
- **SQLite Database**: `benchmarks.db` with history
- **7 Categories**: Navigation, interaction, extraction, stealth, cost, latency, success_rate
- **5% Threshold**: Configurable regression detection
- **CI Gate**: Fails build on regression
- **HTML Reports**: Visual trends and alerts

#### 3.2.4 Architecture Visualization
- **React Flow**: Interactive, responsive diagram
- **8 Views**: Overview, Providers, Routing, Privacy, Billing, MCP, Deployment, Data Flow
- **30+ Nodes**: Color-coded by category
- **Searchable**: Filter and explore

#### 3.2.5 Documentation Suite
- **DESIGN_DOCUMENT.md**: This document
- **PORTFOLIO_CASE_STUDY.md**: Business case and results
- **BEFORE_AFTER.md**: Detailed comparison
- **Interactive Tree**: Expandable/collapsible documentation

## 4. Why Changes Were Made

### 4.1 African Market Relevance
- Africa has 1.4B people with growing digital economy
- Mobile money dominates payments (M-Pesa alone >$1B/day)
- Government digitization accelerating (eCitizen, Irembo, Ghana.gov)
- Unique USSD-based interfaces for financial inclusion
- Local compliance requirements (NDPR, POPIA, Kenya DPA, etc.)

### 4.2 Technical Excellence
- Modular connector architecture follows SOLID principles
- Benchmark regression ensures performance stability
- MCP integration enables AI agent interoperability
- Security-first design with audit trails
- Comprehensive test coverage

### 4.3 Portfolio Differentiation
- **New Category**: Browser Automation for AI Agents
- **African Expertise**: Deep domain knowledge demonstrated
- **Full Stack**: Connectors → MCP → Benchmarks → Viz → Docs
- **Production Ready**: CI/CD, security scanning, multi-arch Docker

## 5. Technology Decisions

| Component | Choice | Rationale |
|-----------|--------|-----------|
| Language | Python 3.11+ | Original project, rich ecosystem |
| Browser | Playwright + CDP | Stealth, reliability, cross-browser |
| Async | asyncio | Native Python async, performance |
| Database | SQLite | Zero-config, portable, sufficient |
| Visualization | React Flow | Interactive, React ecosystem |
| MCP | stdio transport | Simplest, most compatible |
| CI/CD | GitHub Actions | Native integration, free for public |
| Security | TruffleHog, Semgrep, Bandit, Safety | Comprehensive coverage |

## 6. Security Decisions

### 6.1 Credential Handling
- Environment variables only (never in code)
- `sensitive_data` parameter for domain-scoped secrets
- No credential logging or storage

### 6.2 Browser Security
- Stealth mode evades bot detection
- Domain allow/block lists
- Local browser profile isolation
- Container sandboxing for CI

### 6.3 Audit Trail
- Every navigation logged
- Every action recorded
- Screenshots at key steps
- Full trace export for compliance

## 7. Performance Decisions

### 7.1 Benchmark Categories
1. **Navigation**: Page load, DOM ready, network idle
2. **Interaction**: Click, fill, wait, scroll latency
3. **Extraction**: Selector query, text content, table parse
4. **Stealth**: Bot detection score, fingerprint entropy
5. **Cost**: Token usage, API calls, compute time
6. **Latency**: End-to-end task completion
7. **Success Rate**: Completion percentage over 100 runs

### 7.2 Regression Detection
- Baseline: Median of last 5 runs
- Threshold: 5% (configurable)
- Trend: Linear regression on history
- Alert: CI failure + HTML report

## 8. Scalability Considerations

### 8.1 Horizontal Scaling
- Stateless connector instances
- Shared benchmark database
- MCP server can run multiple workers
- Docker multi-arch for edge deployment

### 8.2 Connector Extensibility
- Registry pattern for easy addition
- Base class enforces interface
- Category-based organization
- Configuration-driven behavior

## 9. Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      GitHub Actions CI/CD                   │
│  ┌──────┐ ┌──────┐ ┌────────┐ ┌────────┐ ┌──────────────┐  │
│  │ Lint │ │ Test │ │Security│ │Benchmark│ │ Build/Deploy │  │
│  └──────┘ └──────┘ └────────┘ └────────┘ └──────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              ▼               ▼               ▼
       ┌────────────┐  ┌────────────┐  ┌────────────┐
       │ Docker Hub │  │GitHub Pages│  │ PyPI       │
       │ Multi-arch │  │Architecture│  │ Package    │
       │ Images     │  │Viz + Tree  │  │ Release    │
       └────────────┘  └────────────┘  └────────────┘
```

## 10. Testing Strategy

### 10.1 Test Pyramid
- **Unit Tests**: 15+ (connector logic, benchmark DB, utilities)
- **Integration Tests**: 10+ (browser automation, MCP tools)
- **E2E Tests**: 5+ (full task flows with real websites)
- **Benchmark Tests**: 7 categories × multiple scenarios

### 10.2 CI Pipeline
1. **Lint**: ruff, mypy, codespell
2. **Type Check**: mypy strict mode
3. **Unit Tests**: pytest with coverage
4. **Integration Tests**: Headed browser tests
5. **Security**: TruffleHog, Semgrep, Bandit, Safety, SBOM
4. **Benchmark**: Regression gate
5. **Build**: Docker multi-arch, docs deploy

## 11. Future Improvements

### 11.1 Short Term (1-2 weeks)
- [ ] HTTP/SSE MCP transport
- [ ] More African countries (Ethiopia, Egypt, Morocco)
- [ ] Connector for USSD-based banking (Nigeria *901#, etc.)
- [ ] Visual regression testing with screenshots

### 11.2 Medium Term (1-2 months)
- [ ] Connector marketplace / registry
- [ ] AI-powered connector generation from OpenAPI
- [ ] Distributed benchmark runners
- [ ] Real-time dashboard for monitoring

### 11.3 Long Term (3-6 months)
- [ ] Multi-agent orchestration for complex workflows
- [ ] Federated learning for stealth improvement
- [ ] African language support (Swahili, Amharic, etc.)
- [ ] Compliance automation (NDPR, POPIA reports)

---

**Author**: George Nakisisa  
**Company**: GICT Africa Technologies  
**Website**: https://gictafrica.com  
**Date**: 2026-12-19