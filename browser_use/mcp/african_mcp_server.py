"""
Enhanced MCP Server for browser-use with African automation tools.

Provides 8 African-specific tools for browser automation:
- african_mobile_money_check_balance
- african_banking_transfer
- african_government_service_lookup
- african_ussd_simulator
- african_ecommerce_price_check
- african_telco_airtime_purchase
- african_identity_verification
- african_benchmark_regression

Plus 5 resources and 4 prompts.
"""

import json
import asyncio
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import sqlite3
import os

from mcp.server import Server
from mcp.types import Tool, Resource, Prompt, TextContent
from mcp.server.stdio import stdio_server

from browser_use.connectors.african import (
    CONNECTOR_REGISTRY,
    get_connector,
    list_connectors,
    ConnectorConfig,
)
from browser_use import Agent, Browser
from browser_use.agent.views import AgentHistoryList


# ==================== Database for Benchmark Regression ====================

class BenchmarkDB:
    """SQLite database for benchmark regression detection."""

    def __init__(self, db_path: str = "benchmarks.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS benchmarks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    category TEXT NOT NULL,
                    test_name TEXT NOT NULL,
                    value REAL NOT NULL,
                    unit TEXT NOT NULL,
                    metadata TEXT,
                    git_commit TEXT,
                    branch TEXT
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_category_timestamp
                ON benchmarks(category, timestamp)
            """)

    def record(self, category: str, test_name: str, value: float, unit: str,
               metadata: Optional[Dict] = None, git_commit: Optional[str] = None,
               branch: Optional[str] = None):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO benchmarks (timestamp, category, test_name, value, unit, metadata, git_commit, branch)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (datetime.utcnow().isoformat(), category, test_name, value, unit,
                  json.dumps(metadata) if metadata else None, git_commit, branch))

    def get_history(self, category: str, test_name: str, limit: int = 100) -> List[Dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT * FROM benchmarks
                WHERE category = ? AND test_name = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (category, test_name, limit))
            return [dict(row) for row in cursor.fetchall()]

    def check_regression(self, category: str, test_name: str, current_value: float,
                         threshold: float = 0.05) -> Dict:
        """Check if current value represents a regression."""
        history = self.get_history(category, test_name, limit=10)
        if len(history) < 2:
            return {"regression": False, "reason": "insufficient_history"}

        # Calculate baseline (median of last 5 runs)
        recent_values = [h["value"] for h in history[:5]]
        baseline = sorted(recent_values)[len(recent_values) // 2]

        # Check for regression
        change_pct = (current_value - baseline) / baseline if baseline != 0 else 0
        is_regression = abs(change_pct) > threshold

        return {
            "regression": is_regression,
            "current_value": current_value,
            "baseline": baseline,
            "change_percent": change_pct * 100,
            "threshold_percent": threshold * 100,
            "history_count": len(history),
        }


# ==================== MCP Server ====================

benchmark_db = BenchmarkDB()
active_browsers: Dict[str, Browser] = {}
active_agents: Dict[str, Agent] = {}


def create_mcp_server() -> Server:
    """Create and configure the MCP server."""
    server = Server("browser-use-africa")

    # --- Tools ---

    @server.list_tools()
    async def list_tools() -> List[Tool]:
        return [
            Tool(
                name="african_mobile_money_check_balance",
                description="Check balance for African mobile money accounts (M-Pesa, MTN MoMo, Airtel Money, Orange Money, Flutterwave, Paystack, Wave, EcoCash)",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "provider": {"type": "string", "enum": ["mpesa_daraja", "mtn_momo", "airtel_money", "orange_money", "flutterwave", "paystack", "wave", "ecocash"]},
                        "phone": {"type": "string"},
                        "credentials": {"type": "object"},
                    },
                    "required": ["provider", "phone"],
                },
            ),
            Tool(
                name="african_banking_transfer",
                description="Execute bank transfer via African banking portals (Equity, KCB, Absa, Stanbic, Standard Bank, GTBank, Access, Zenith)",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "bank": {"type": "string", "enum": ["equity_bank", "kcb", "absabank", "stanbic", "standard_bank", "gtbank", "access_bank", "zenith_bank"]},
                        "account": {"type": "string"},
                        "amount": {"type": "number"},
                        "reference": {"type": "string"},
                        "credentials": {"type": "object"},
                    },
                    "required": ["bank", "account", "amount"],
                },
            ),
            Tool(
                name="african_government_service_lookup",
                description="Lookup government services (eCitizen Kenya, NIN Nigeria, Ghana.gov, Rwanda Irembo, SA Home Affairs)",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "service": {"type": "string", "enum": ["ecitizen_kenya", "nin_nigeria", "ghana_gov", "rwanda_irembo", "sa_home_affairs"]},
                        "action": {"type": "string"},
                        "params": {"type": "object"},
                        "credentials": {"type": "object"},
                    },
                    "required": ["service", "action"],
                },
            ),
            Tool(
                name="african_ussd_simulator",
                description="Simulate USSD sessions for African telcos (Safaricom *100#, MTN *170#, Airtel *185#, Orange *126#)",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "telco": {"type": "string", "enum": ["safaricom_ussd", "mtn_ussd", "airtel_ussd", "orange_ussd"]},
                        "ussd_code": {"type": "string"},
                        "credentials": {"type": "object"},
                    },
                    "required": ["telco"],
                },
            ),
            Tool(
                name="african_ecommerce_price_check",
                description="Check product prices on African e-commerce platforms (Jumia, Kilimall, Takealot, Konga)",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "platform": {"type": "string", "enum": ["jumia", "kilimall", "takealot", "konga", "jumia_nigeria"]},
                        "query": {"type": "string"},
                        "product_url": {"type": "string"},
                    },
                    "required": ["platform"],
                },
            ),
            Tool(
                name="african_telco_airtime_purchase",
                description="Purchase airtime/data via African telco portals",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "telco": {"type": "string", "enum": ["safaricom_ussd", "mtn_ussd", "airtel_ussd", "orange_ussd"]},
                        "amount": {"type": "number"},
                        "phone": {"type": "string"},
                        "bundle": {"type": "string"},
                        "credentials": {"type": "object"},
                    },
                    "required": ["telco", "amount"],
                },
            ),
            Tool(
                name="african_identity_verification",
                description="Verify identity documents (NIN, Ghana Card, SA ID, Passport) via government portals",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "document_type": {"type": "string", "enum": ["nin", "ghana_card", "sa_id", "passport", "drivers_license"]},
                        "document_number": {"type": "string"},
                        "country": {"type": "string"},
                    },
                    "required": ["document_type", "document_number"],
                },
            ),
            Tool(
                name="african_benchmark_regression",
                description="Record and check benchmark regression for browser automation tasks",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "enum": ["record", "check", "history"]},
                        "category": {"type": "string"},
                        "test_name": {"type": "string"},
                        "value": {"type": "number"},
                        "unit": {"type": "string"},
                        "threshold": {"type": "number", "default": 0.05},
                    },
                    "required": ["action", "category", "test_name"],
                },
            ),
        ]

    @server.call_tool()
    async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
        try:
            if name == "african_mobile_money_check_balance":
                return await _mobile_money_balance(arguments)
            elif name == "african_banking_transfer":
                return await _banking_transfer(arguments)
            elif name == "african_government_service_lookup":
                return await _government_lookup(arguments)
            elif name == "african_ussd_simulator":
                return await _ussd_simulator(arguments)
            elif name == "african_ecommerce_price_check":
                return await _ecommerce_price_check(arguments)
            elif name == "african_telco_airtime_purchase":
                return await _telco_airtime(arguments)
            elif name == "african_identity_verification":
                return await _identity_verification(arguments)
            elif name == "african_benchmark_regression":
                return await _benchmark_regression(arguments)
            else:
                return [TextContent(type="text", text=f"Unknown tool: {name}")]
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {str(e)}")]

    # --- Resources ---

    @server.list_resources()
    async def list_resources() -> List[Resource]:
        return [
            Resource(
                uri="africa://connectors/mobile-money",
                name="African Mobile Money Connectors",
                description="List of all supported mobile money providers and their capabilities",
                mimeType="application/json",
            ),
            Resource(
                uri="africa://connectors/banking",
                name="African Banking Connectors",
                description="List of all supported banks and their capabilities",
                mimeType="application/json",
            ),
            Resource(
                uri="africa://connectors/government",
                name="African Government Service Connectors",
                description="List of all supported government portals and services",
                mimeType="application/json",
            ),
            Resource(
                uri="africa://connectors/ecommerce",
                name="African E-commerce Connectors",
                description="List of all supported e-commerce platforms",
                mimeType="application/json",
            ),
            Resource(
                uri="africa://connectors/telco",
                name="African Telco USSD Connectors",
                description="List of all supported telco USSD simulators",
                mimeType="application/json",
            ),
        ]

    @server.read_resource()
    async def read_resource(uri: str) -> str:
        if uri == "africa://connectors/mobile-money":
            return json.dumps(list_connectors()["mobile_money"], indent=2)
        elif uri == "africa://connectors/banking":
            return json.dumps(list_connectors()["banking"], indent=2)
        elif uri == "africa://connectors/government":
            return json.dumps(list_connectors()["government"], indent=2)
        elif uri == "africa://connectors/ecommerce":
            return json.dumps(list_connectors()["ecommerce"], indent=2)
        elif uri == "africa://connectors/telco":
            return json.dumps(list_connectors()["telco"], indent=2)
        else:
            raise ValueError(f"Unknown resource: {uri}")

    # --- Prompts ---

    @server.list_prompts()
    async def list_prompts() -> List[Prompt]:
        return [
            Prompt(
                name="african_fintech_automation",
                description="Generate browser automation script for African fintech workflows",
                arguments=[
                    {"name": "workflow", "description": "Workflow type: mobile_money_transfer, bank_transfer, bill_payment, airtime_purchase", "required": True},
                    {"name": "country", "description": "Target country (KE, NG, GH, ZA, UG, TZ, RW, etc.)", "required": True},
                    {"name": "amount", "description": "Transaction amount", "required": True},
                ],
            ),
            Prompt(
                name="african_compliance_check",
                description="Generate browser automation for compliance verification (KYC, AML, regulatory reporting)",
                arguments=[
                    {"name": "regulation", "description": "Regulation type: KYC, AML, PSD2, NDPR, POPIA", "required": True},
                    {"name": "country", "description": "Target country", "required": True},
                ],
            ),
            Prompt(
                name="african_ussd_testing",
                description="Generate USSD simulation test cases for African telcos",
                arguments=[
                    {"name": "telco", "description": "Telco: safaricom, mtn, airtel, orange", "required": True},
                    {"name": "service", "description": "Service: balance, airtime, data, mobile_money", "required": True},
                ],
            ),
            Prompt(
                name="african_benchmark_suite",
                description="Generate benchmark test suite for African website automation",
                arguments=[
                    {"name": "category", "description": "Category: mobile_money, banking, government, ecommerce, telco", "required": True},
                    {"name": "metrics", "description": "Metrics to measure: latency, success_rate, stealth_score", "required": True},
                ],
            ),
        ]

    @server.get_prompt()
    async def get_prompt(name: str, arguments: Dict[str, str]) -> str:
        if name == "african_fintech_automation":
            return _generate_fintech_prompt(arguments)
        elif name == "african_compliance_check":
            return _generate_compliance_prompt(arguments)
        elif name == "african_ussd_testing":
            return _generate_ussd_prompt(arguments)
        elif name == "african_benchmark_suite":
            return _generate_benchmark_prompt(arguments)
        else:
            raise ValueError(f"Unknown prompt: {name}")

    return server


# ==================== Tool Implementations ====================

async def _mobile_money_balance(args: Dict) -> List[TextContent]:
    provider = args["provider"]
    phone = args["phone"]
    credentials = args.get("credentials", {})

    connector_class = get_connector("mobile_money", provider)
    if not connector_class:
        return [TextContent(type="text", text=f"Unknown provider: {provider}")]

    config = ConnectorConfig(
        base_url=connector_class.BASE_URL,
        **credentials,
    )

    connector = connector_class(config)
    # Setup browser would happen here
    result = await connector.execute_task("check_balance")
    return [TextContent(type="text", text=json.dumps(result.to_dict(), indent=2))]


async def _banking_transfer(args: Dict) -> List[TextContent]:
    bank = args["bank"]
    account = args["account"]
    amount = args["amount"]
    reference = args.get("reference", "")
    credentials = args.get("credentials", {})

    connector_class = get_connector("banking", bank)
    if not connector_class:
        return [TextContent(type="text", text=f"Unknown bank: {bank}")]

    config = ConnectorConfig(
        base_url=connector_class.BASE_URL,
        **credentials,
    )

    connector = connector_class(config)
    result = await connector.execute_task("transfer", account=account, amount=amount, reference=reference)
    return [TextContent(type="text", text=json.dumps(result.to_dict(), indent=2))]


async def _government_lookup(args: Dict) -> List[TextContent]:
    service = args["service"]
    action = args["action"]
    params = args.get("params", {})
    credentials = args.get("credentials", {})

    connector_class = get_connector("government", service)
    if not connector_class:
        return [TextContent(type="text", text=f"Unknown service: {service}")]

    config = ConnectorConfig(
        base_url=connector_class.BASE_URL,
        **credentials,
    )

    connector = connector_class(config)
    result = await connector.execute_task(action, **params)
    return [TextContent(type="text", text=json.dumps(result.to_dict(), indent=2))]


async def _ussd_simulator(args: Dict) -> List[TextContent]:
    telco = args["telco"]
    ussd_code = args.get("ussd_code", "*100#")
    credentials = args.get("credentials", {})

    connector_class = get_connector("telco", telco)
    if not connector_class:
        return [TextContent(type="text", text=f"Unknown telco: {telco}")]

    config = ConnectorConfig(
        base_url=connector_class.BASE_URL,
        **credentials,
    )

    connector = connector_class(config)
    result = await connector.execute_task("ussd_simulate", ussd_code=ussd_code)
    return [TextContent(type="text", text=json.dumps(result.to_dict(), indent=2))]


async def _ecommerce_price_check(args: Dict) -> List[TextContent]:
    platform = args["platform"]
    query = args.get("query", "")
    product_url = args.get("product_url", "")

    connector_class = get_connector("ecommerce", platform)
    if not connector_class:
        return [TextContent(type="text", text=f"Unknown platform: {platform}")]

    config = ConnectorConfig(base_url=connector_class.BASE_URL)
    connector = connector_class(config)

    if product_url:
        result = await connector.execute_task("get_price", product_url=product_url)
    else:
        result = await connector.execute_task("search_products", query=query)

    return [TextContent(type="text", text=json.dumps(result.to_dict(), indent=2))]


async def _telco_airtime(args: Dict) -> List[TextContent]:
    telco = args["telco"]
    amount = args["amount"]
    phone = args.get("phone", "")
    bundle = args.get("bundle", "")
    credentials = args.get("credentials", {})

    connector_class = get_connector("telco", telco)
    if not connector_class:
        return [TextContent(type="text", text=f"Unknown telco: {telco}")]

    config = ConnectorConfig(
        base_url=connector_class.BASE_URL,
        **credentials,
    )

    connector = connector_class(config)
    if bundle:
        result = await connector.execute_task("buy_data", bundle=bundle)
    else:
        result = await connector.execute_task("buy_airtime", amount=amount, phone=phone)

    return [TextContent(type="text", text=json.dumps(result.to_dict(), indent=2))]


async def _identity_verification(args: Dict) -> List[TextContent]:
    document_type = args["document_type"]
    document_number = args["document_number"]
    country = args.get("country", "")

    # Map document types to government services
    service_map = {
        "nin": "nin_nigeria",
        "ghana_card": "ghana_gov",
        "sa_id": "sa_home_affairs",
        "passport": "ecitizen_kenya",  # or other
        "drivers_license": "ecitizen_kenya",
    }

    service = service_map.get(document_type)
    if not service:
        return [TextContent(type="text", text=f"Unknown document type: {document_type}")]

    connector_class = get_connector("government", service)
    if not connector_class:
        return [TextContent(type="text", text=f"Service not available: {service}")]

    config = ConnectorConfig(base_url=connector_class.BASE_URL)
    connector = connector_class(config)

    action_map = {
        "nin": "verify_nin",
        "ghana_card": "verify_nin",  # similar
        "sa_id": "verify_nin",
        "passport": "passport_application",
        "drivers_license": "driving_license",
    }

    action = action_map.get(document_type, "verify_nin")
    result = await connector.execute_task(action, **{document_type: document_number})

    return [TextContent(type="text", text=json.dumps(result.to_dict(), indent=2))]


async def _benchmark_regression(args: Dict) -> List[TextContent]:
    action = args["action"]
    category = args["category"]
    test_name = args["test_name"]
    value = args.get("value", 0)
    unit = args.get("unit", "ms")
    threshold = args.get("threshold", 0.05)

    if action == "record":
        benchmark_db.record(category, test_name, value, unit)
        return [TextContent(type="text", text=f"Recorded benchmark: {category}/{test_name} = {value} {unit}")]

    elif action == "check":
        result = benchmark_db.check_regression(category, test_name, value, threshold)
        return [TextContent(type="text", text=json.dumps(result, indent=2))]

    elif action == "history":
        history = benchmark_db.get_history(category, test_name)
        return [TextContent(type="text", text=json.dumps(history, indent=2))]

    else:
        return [TextContent(type="text", text=f"Unknown action: {action}")]


# ==================== Prompt Generators ====================

def _generate_fintech_prompt(args: Dict) -> str:
    workflow = args.get("workflow", "mobile_money_transfer")
    country = args.get("country", "KE")
    amount = args.get("amount", "1000")

    providers = {
        "KE": "mpesa_daraja",
        "UG": "mtn_momo",
        "GH": "mtn_momo",
        "NG": "flutterwave",
        "ZA": "standard_bank",
        "TZ": "mtn_momo",
        "RW": "mtn_momo",
    }

    provider = providers.get(country, "mpesa_daraja")
    currency_map = {
        "KE": "KES", "UG": "UGX", "GH": "GHS", "NG": "NGN",
        "ZA": "ZAR", "TZ": "TZS", "RW": "RWF"
    }
    currency = currency_map.get(country, "USD")

    return f"""Create a browser automation script for {workflow} in {country} using browser-use.

Target: {provider}
Amount: {amount} {currency}

Requirements:
1. Use the appropriate African connector from browser_use.connectors.african
2. Handle authentication securely (use environment variables for credentials)
3. Implement proper error handling and retries
4. Take screenshots at key steps
5. Log all actions for audit trail
6. Return structured result with transaction reference

Example structure:
```python
from browser_use.connectors.african import get_connector, ConnectorConfig

connector_class = get_connector("mobile_money", "{provider}")
config = ConnectorConfig(
    base_url=connector_class.BASE_URL,
    phone=os.getenv("PHONE"),
    api_key=os.getenv("API_KEY"),
)
connector = connector_class(config)
result = await connector.execute_task("check_balance")
```
"""
def _generate_compliance_prompt(args: Dict) -> str:
    regulation = args.get("regulation", "KYC")
    country = args.get("country", "KE")

    return f"""Create a browser automation script for {regulation} compliance verification in {country}.

Regulation: {regulation}
Country: {country}

Target government portals:
- KE: eCitizen (ecitizen_kenya)
- NG: NIMC (nin_nigeria)
- GH: Ghana.gov (ghana_gov)
- RW: Irembo (rwanda_irembo)
- ZA: Home Affairs (sa_home_affairs)

Requirements:
1. Verify identity documents (NIN, Ghana Card, SA ID, Passport)
2. Check regulatory status (business registration, tax compliance)
3. Generate compliance report with screenshots
4. Handle rate limiting and captchas
5. Audit trail for all actions
6. Secure credential handling

Key checks:
- KYC: Identity verification, address proof, source of funds
- AML: Transaction monitoring, sanctions screening, PEP checks
- NDPR/POPIA: Data protection compliance, consent management
- PSD2: Strong customer authentication, API access controls"""


def _generate_ussd_prompt(args: Dict) -> str:
    telco = args.get("telco", "safaricom")
    service = args.get("service", "balance")

    ussd_codes = {
        "safaricom": "*100#",
        "mtn": "*170#",
        "airtel": "*185#",
        "orange": "*126#",
    }

    code = ussd_codes.get(telco, "*100#")

    return f"""Create USSD simulation test cases for {telco.upper()} ({code}) - {service} service.

Telco: {telco}
USSD Code: {code}
Service: {service}

Test scenarios:
1. Happy path - successful {service} query
2. Invalid input handling
3. Network timeout simulation
4. Session expiry handling
5. Multi-step menu navigation
6. Error message verification
7. Balance/transaction confirmation

Use the african_ussd_simulator tool with the {telco}_ussd connector.

Expected flow:
1. Dial USSD code
2. Navigate menu to {service}
3. Confirm action
4. Verify response contains expected data
5. Handle any PIN/authentication prompts
6. End session cleanly"""


def _generate_benchmark_prompt(args: Dict) -> str:
    category = args.get("category", "mobile_money")
    metrics = args.get("metrics", "latency,success_rate,stealth_score")

    return f"""Create benchmark test suite for African {category} website automation.

Category: {category}
Metrics: {metrics}

Test cases to implement:
1. Page load time (navigation timing)
2. Element interaction latency (click, fill, wait)
3. Authentication flow duration
4. Transaction completion time
5. Success rate over 100 runs
6. Stealth score (bot detection evasion)
7. Memory/CPU usage during automation
8. Error recovery time

Use the african_benchmark_regression tool to record and track regressions.

Benchmark categories:
- mobile_money: M-Pesa, MTN MoMo, Airtel Money, etc.
- banking: Equity, KCB, Absa, Stanbic, etc.
- government: eCitizen, NIN, Ghana.gov, Irembo, etc.
- ecommerce: Jumia, Kilimall, Takealot, Konga
- telco: Safaricom, MTN, Airtel, Orange USSD

CI/CD Integration:
- Run benchmarks on every PR
- Fail if regression > 5% threshold
- Generate HTML report with trends
- Alert on consistent degradations"""


# ==================== Main Entry Point ====================

async def main():
    """Run the MCP server."""
    server = create_mcp_server()
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream)


if __name__ == "__main__":
    asyncio.run(main())