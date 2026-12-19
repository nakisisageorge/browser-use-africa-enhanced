"""
Mobile Money Connectors for African payment providers.

Supports: M-Pesa Daraja, MTN MoMo, Airtel Money, Orange Money, Flutterwave, Paystack, Wave, EcoCash
"""

from typing import Optional, Dict, Any
from .base import AfricanConnector, ConnectorConfig, ConnectorResult, ConnectorStatus


class MPesaDarajaConnector(AfricanConnector):
    """M-Pesa Daraja API (Kenya) - Safaricom's official API platform."""

    NAME = "mpesa_daraja"
    CATEGORY = "mobile_money"
    BASE_URL = "https://api.safaricom.co.ke"
    LOGIN_URL = "https://developer.safaricom.co.ke"
    SUPPORTED_COUNTRIES = ["KE"]
    SUPPORTED_CURRENCIES = ["KES"]
    REQUIRED_CREDENTIALS = ["consumer_key", "consumer_secret", "shortcode", "passkey"]

    async def authenticate(self) -> ConnectorResult:
        """Authenticate with M-Pesa Daraja using OAuth."""
        async def _auth():
            if not self.page:
                return ConnectorResult(
                    status=ConnectorStatus.ERROR,
                    error="Page not initialized",
                )

            # Navigate to Daraja portal
            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")

            # For API-based auth, we'd use the consumer key/secret to get access token
            # This is a browser automation fallback for portal access
            self.log("Navigated to M-Pesa Daraja portal")

            # Check if already logged in
            try:
                await self.page.wait_for_selector(".dashboard, .user-menu", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                # Need to login
                self.log("Login required for Daraja portal")
                return ConnectorResult(
                    status=ConnectorStatus.AUTH_REQUIRED,
                    error="Manual login required - use API credentials for automated access",
                )

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        """Execute M-Pesa specific tasks."""
        task_map = {
            "check_balance": self._check_balance,
            "stk_push": self._stk_push,
            "b2c_payment": self._b2c_payment,
            "b2b_payment": self._b2b_payment,
            "transaction_status": self._transaction_status,
            "reversal": self._reversal,
            "register_urls": self._register_urls,
        }

        if task not in task_map:
            return ConnectorResult(
                status=ConnectorStatus.ERROR,
                error=f"Unknown task: {task}. Available: {list(task_map.keys())}",
            )

        return await task_map[task](**kwargs)

    async def _check_balance(self, **kwargs) -> ConnectorResult:
        """Check M-Pesa account balance via portal."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/dashboard", wait_until="networkidle")
            await self.page.wait_for_selector(".balance, [data-testid='balance']", timeout=10000)
            balance_text = await self.page.text_content(".balance, [data-testid='balance']")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance_text})

        return await self._retry_operation(_task)

    async def _stk_push(self, phone: str, amount: float, account_ref: str, description: str, **kwargs) -> ConnectorResult:
        """Initiate STK Push (Lipa Na M-Pesa Online)."""
        async def _task():
            # Navigate to STK Push simulator/test page
            await self.page.goto(f"{self.LOGIN_URL}/stk-push", wait_until="networkidle")
            await self.fill_form({
                "input[name='phone']": phone,
                "input[name='amount']": str(amount),
                "input[name='account_ref']": account_ref,
                "textarea[name='description']": description,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result, .response", timeout=15000)
            result_text = await self.page.text_content(".result, .response")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result_text})

        return await self._retry_operation(_task)

    async def _b2c_payment(self, phone: str, amount: float, remarks: str, **kwargs) -> ConnectorResult:
        """Business to Customer payment."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/b2c", wait_until="networkidle")
            await self.fill_form({
                "input[name='phone']": phone,
                "input[name='amount']": str(amount),
                "input[name='remarks']": remarks,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result_text = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result_text})

        return await self._retry_operation(_task)

    async def _b2b_payment(self, shortcode: str, amount: float, account_ref: str, **kwargs) -> ConnectorResult:
        """Business to Business payment."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/b2b", wait_until="networkidle")
            await self.fill_form({
                "input[name='shortcode']": shortcode,
                "input[name='amount']": str(amount),
                "input[name='account_ref']": account_ref,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result_text = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result_text})

        return await self._retry_operation(_task)

    async def _transaction_status(self, transaction_id: str, **kwargs) -> ConnectorResult:
        """Check transaction status."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/transactions/{transaction_id}", wait_until="networkidle")
            await self.page.wait_for_selector(".status, .transaction-details", timeout=10000)
            status = await self.page.text_content(".status")
            details = await self.page.text_content(".transaction-details")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": status, "details": details})

        return await self._retry_operation(_task)

    async def _reversal(self, transaction_id: str, amount: float, **kwargs) -> ConnectorResult:
        """Request transaction reversal."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/reversal", wait_until="networkidle")
            await self.fill_form({
                "input[name='transaction_id']": transaction_id,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result_text = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result_text})

        return await self._retry_operation(_task)

    async def _register_urls(self, confirmation_url: str, validation_url: str, **kwargs) -> ConnectorResult:
        """Register C2B confirmation and validation URLs."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/register-urls", wait_until="networkidle")
            await self.fill_form({
                "input[name='confirmation_url']": confirmation_url,
                "input[name='validation_url']": validation_url,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=10000)
            result_text = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result_text})

        return await self._retry_operation(_task)


class MTNMoMoConnector(AfricanConnector):
    """MTN Mobile Money (Uganda, Ghana, Rwanda, Zambia, etc.)"""

    NAME = "mtn_momo"
    CATEGORY = "mobile_money"
    BASE_URL = "https://momodeveloper.mtn.com"
    LOGIN_URL = "https://momodeveloper.mtn.com/login"
    SUPPORTED_COUNTRIES = ["UG", "GH", "RW", "ZM", "CI", "CM", "BF", "BJ", "GN", "LR", "SL", "TG"]
    SUPPORTED_CURRENCIES = ["UGX", "GHS", "RWF", "ZMW", "XOF"]
    REQUIRED_CREDENTIALS = ["api_user", "api_key", "subscription_key"]

    async def authenticate(self) -> ConnectorResult:
        """Authenticate with MTN MoMo Developer Portal."""
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard, .user-profile", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(
                    status=ConnectorStatus.AUTH_REQUIRED,
                    error="Login required - use API credentials for automated access",
                )

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "request_to_pay": self._request_to_pay,
            "get_balance": self._get_balance,
            "transfer": self._transfer,
            "get_transaction_status": self._get_transaction_status,
            "create_api_user": self._create_api_user,
        }

        if task not in task_map:
            return ConnectorResult(
                status=ConnectorStatus.ERROR,
                error=f"Unknown task: {task}. Available: {list(task_map.keys())}",
            )

        return await task_map[task](**kwargs)

    async def _request_to_pay(self, phone: str, amount: float, currency: str, payer_message: str, payee_note: str, **kwargs) -> ConnectorResult:
        """Request to Pay (customer pays merchant)."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/request-to-pay", wait_until="networkidle")
            await self.fill_form({
                "input[name='phone']": phone,
                "input[name='amount']": str(amount),
                "select[name='currency']": currency,
                "input[name='payer_message']": payer_message,
                "input[name='payee_note']": payee_note,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _get_balance(self, **kwargs) -> ConnectorResult:
        """Get account balance."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/balance", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _transfer(self, phone: str, amount: float, currency: str, **kwargs) -> ConnectorResult:
        """Transfer money to another MTN MoMo user."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/transfer", wait_until="networkidle")
            await self.fill_form({
                "input[name='phone']": phone,
                "input[name='amount']": str(amount),
                "select[name='currency']": currency,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _get_transaction_status(self, transaction_ref: str, **kwargs) -> ConnectorResult:
        """Get transaction status by reference."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/transaction/{transaction_ref}", wait_until="networkidle")
            await self.page.wait_for_selector(".status", timeout=10000)
            status = await self.page.text_content(".status")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": status})

        return await self._retry_operation(_task)

    async def _create_api_user(self, callback_url: str, **kwargs) -> ConnectorResult:
        """Create API user for sandbox/production."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/api-user/create", wait_until="networkidle")
            await self.fill_form({
                "input[name='callback_url']": callback_url,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=10000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class AirtelMoneyConnector(AfricanConnector):
    """Airtel Money (Nigeria, Kenya, Uganda, Tanzania, Rwanda, Malawi, Zambia, etc.)"""

    NAME = "airtel_money"
    CATEGORY = "mobile_money"
    BASE_URL = "https://openapi.airtel.africa"
    LOGIN_URL = "https://developer.airtel.africa/login"
    SUPPORTED_COUNTRIES = ["NG", "KE", "UG", "TZ", "RW", "MW", "ZM", "TD", "GA", "NE", "BF"]
    SUPPORTED_CURRENCIES = ["NGN", "KES", "UGX", "TZS", "RWF", "MWK", "ZMW", "XAF"]
    REQUIRED_CREDENTIALS = ["client_id", "client_secret"]

    async def authenticate(self) -> ConnectorResult:
        """Authenticate with Airtel Money Developer Portal."""
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard, .user-menu", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(
                    status=ConnectorStatus.AUTH_REQUIRED,
                    error="Login required - use OAuth2 client credentials for automated access",
                )

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "ussd_push": self._ussd_push,
            "merchant_payment": self._merchant_payment,
            "balance_inquiry": self._balance_inquiry,
            "transaction_status": self._transaction_status,
            "refund": self._refund,
        }

        if task not in task_map:
            return ConnectorResult(
                status=ConnectorStatus.ERROR,
                error=f"Unknown task: {task}. Available: {list(task_map.keys())}",
            )

        return await task_map[task](**kwargs)

    async def _ussd_push(self, phone: str, amount: float, currency: str, **kwargs) -> ConnectorResult:
        """Send USSD push for payment authorization."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/ussd-push", wait_until="networkidle")
            await self.fill_form({
                "input[name='phone']": phone,
                "input[name='amount']": str(amount),
                "select[name='currency']": currency,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _merchant_payment(self, phone: str, amount: float, currency: str, reference: str, **kwargs) -> ConnectorResult:
        """Process merchant payment."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/merchant-payment", wait_until="networkidle")
            await self.fill_form({
                "input[name='phone']": phone,
                "input[name='amount']": str(amount),
                "select[name='currency']": currency,
                "input[name='reference']": reference,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _balance_inquiry(self, **kwargs) -> ConnectorResult:
        """Check wallet balance."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/balance", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _transaction_status(self, transaction_id: str, **kwargs) -> ConnectorResult:
        """Get transaction status."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/transaction/{transaction_id}", wait_until="networkidle")
            await self.page.wait_for_selector(".status", timeout=10000)
            status = await self.page.text_content(".status")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": status})

        return await self._retry_operation(_task)

    async def _refund(self, transaction_id: str, amount: float, **kwargs) -> ConnectorResult:
        """Process refund."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/refund", wait_until="networkidle")
            await self.fill_form({
                "input[name='transaction_id']": transaction_id,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class OrangeMoneyConnector(AfricanConnector):
    """Orange Money (Côte d'Ivoire, Senegal, Mali, Burkina Faso, etc.)"""

    NAME = "orange_money"
    CATEGORY = "mobile_money"
    BASE_URL = "https://api.orange.com"
    LOGIN_URL = "https://developer.orange.com/login"
    SUPPORTED_COUNTRIES = ["CI", "SN", "ML", "BF", "GN", "BJ", "CM", "CF", "CD", "GA", "GQ", "KM", "MG", "MR", "MU", "RE", "YT"]
    SUPPORTED_CURRENCIES = ["XOF", "XAF"]
    REQUIRED_CREDENTIALS = ["client_id", "client_secret"]

    async def authenticate(self) -> ConnectorResult:
        """Authenticate with Orange Developer Portal."""
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(
                    status=ConnectorStatus.AUTH_REQUIRED,
                    error="Login required - use OAuth2 for automated access",
                )

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "payment_request": self._payment_request,
            "transfer": self._transfer,
            "balance": self._balance,
            "transaction_status": self._transaction_status,
            "webhook_setup": self._webhook_setup,
        }

        if task not in task_map:
            return ConnectorResult(
                status=ConnectorStatus.ERROR,
                error=f"Unknown task: {task}. Available: {list(task_map.keys())}",
            )

        return await task_map[task](**kwargs)

    async def _payment_request(self, phone: str, amount: float, currency: str, description: str, **kwargs) -> ConnectorResult:
        """Request payment from customer."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/orange-money/payment-request", wait_until="networkidle")
            await self.fill_form({
                "input[name='phone']": phone,
                "input[name='amount']": str(amount),
                "select[name='currency']": currency,
                "input[name='description']": description,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _transfer(self, phone: str, amount: float, currency: str, **kwargs) -> ConnectorResult:
        """Transfer to another Orange Money user."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/orange-money/transfer", wait_until="networkidle")
            await self.fill_form({
                "input[name='phone']": phone,
                "input[name='amount']": str(amount),
                "select[name='currency']": currency,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _balance(self, **kwargs) -> ConnectorResult:
        """Check wallet balance."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/orange-money/balance", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _transaction_status(self, transaction_id: str, **kwargs) -> ConnectorResult:
        """Get transaction status."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/orange-money/transaction/{transaction_id}", wait_until="networkidle")
            await self.page.wait_for_selector(".status", timeout=10000)
            status = await self.page.text_content(".status")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": status})

        return await self._retry_operation(_task)

    async def _webhook_setup(self, callback_url: str, **kwargs) -> ConnectorResult:
        """Setup webhook for notifications."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/orange-money/webhooks", wait_until="networkidle")
            await self.fill_form({
                "input[name='callback_url']": callback_url,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=10000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class FlutterwaveConnector(AfricanConnector):
    """Flutterwave (Nigeria, Kenya, Ghana, South Africa, Uganda, Tanzania, etc.)"""

    NAME = "flutterwave"
    CATEGORY = "mobile_money"
    BASE_URL = "https://api.flutterwave.com"
    LOGIN_URL = "https://dashboard.flutterwave.com/login"
    SUPPORTED_COUNTRIES = ["NG", "KE", "GH", "ZA", "UG", "TZ", "RW", "ZM", "MW", "BW", "MZ", "SZ", "LS", "NA", "CM", "CI", "SN", "ML", "BF", "BJ", "TG"]
    SUPPORTED_CURRENCIES = ["NGN", "KES", "GHS", "ZAR", "UGX", "TZS", "RWF", "ZMW", "MWK", "BWP", "MZN", "SZL", "LSL", "NAD", "XAF", "XOF"]
    REQUIRED_CREDENTIALS = ["public_key", "secret_key"]

    async def authenticate(self) -> ConnectorResult:
        """Authenticate with Flutterwave Dashboard."""
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard, .sidebar", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(
                    status=ConnectorStatus.AUTH_REQUIRED,
                    error="Login required - use API keys for automated access",
                )

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "initialize_payment": self._initialize_payment,
            "verify_payment": self._verify_payment,
            "create_transfer": self._create_transfer,
            "get_balance": self._get_balance,
            "get_transactions": self._get_transactions,
            "create_virtual_account": self._create_virtual_account,
        }

        if task not in task_map:
            return ConnectorResult(
                status=ConnectorStatus.ERROR,
                error=f"Unknown task: {task}. Available: {list(task_map.keys())}",
            )

        return await task_map[task](**kwargs)

    async def _initialize_payment(self, amount: float, currency: str, email: str, phone: str, **kwargs) -> ConnectorResult:
        """Initialize payment (returns payment link)."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/payments/new", wait_until="networkidle")
            await self.fill_form({
                "input[name='amount']": str(amount),
                "select[name='currency']": currency,
                "input[name='email']": email,
                "input[name='phone']": phone,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".payment-link, .result", timeout=15000)
            link = await self.page.text_content(".payment-link, .result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"payment_link": link})

        return await self._retry_operation(_task)

    async def _verify_payment(self, transaction_id: str, **kwargs) -> ConnectorResult:
        """Verify payment status."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/transactions/{transaction_id}", wait_until="networkidle")
            await self.page.wait_for_selector(".status", timeout=10000)
            status = await self.page.text_content(".status")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": status})

        return await self._retry_operation(_task)

    async def _create_transfer(self, account_bank: str, account_number: str, amount: float, currency: str, narration: str, **kwargs) -> ConnectorResult:
        """Create bank transfer."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/transfers/new", wait_until="networkidle")
            await self.fill_form({
                "select[name='account_bank']": account_bank,
                "input[name='account_number']": account_number,
                "input[name='amount']": str(amount),
                "select[name='currency']": currency,
                "input[name='narration']": narration,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _get_balance(self, **kwargs) -> ConnectorResult:
        """Get wallet balance."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/balance", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _get_transactions(self, limit: int = 50, **kwargs) -> ConnectorResult:
        """Get transaction history."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/transactions?limit={limit}", wait_until="networkidle")
            await self.page.wait_for_selector(".transactions-table, .transaction-list", timeout=10000)
            transactions = await self.page.text_content(".transactions-table, .transaction-list")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"transactions": transactions})

        return await self._retry_operation(_task)

    async def _create_virtual_account(self, email: str, phone: str, **kwargs) -> ConnectorResult:
        """Create virtual account for customer."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/virtual-accounts/new", wait_until="networkidle")
            await self.fill_form({
                "input[name='email']": email,
                "input[name='phone']": phone,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class PaystackConnector(AfricanConnector):
    """Paystack (Nigeria, Ghana, South Africa, Kenya)"""

    NAME = "paystack"
    CATEGORY = "mobile_money"
    BASE_URL = "https://api.paystack.co"
    LOGIN_URL = "https://dashboard.paystack.com/login"
    SUPPORTED_COUNTRIES = ["NG", "GH", "ZA", "KE"]
    SUPPORTED_CURRENCIES = ["NGN", "GHS", "ZAR", "KES"]
    REQUIRED_CREDENTIALS = ["secret_key", "public_key"]

    async def authenticate(self) -> ConnectorResult:
        """Authenticate with Paystack Dashboard."""
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard, .nav-sidebar", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(
                    status=ConnectorStatus.AUTH_REQUIRED,
                    error="Login required - use API keys for automated access",
                )

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "initialize_transaction": self._initialize_transaction,
            "verify_transaction": self._verify_transaction,
            "create_transfer": self._create_transfer,
            "get_balance": self._get_balance,
            "create_customer": self._create_customer,
            "charge_card": self._charge_card,
        }

        if task not in task_map:
            return ConnectorResult(
                status=ConnectorStatus.ERROR,
                error=f"Unknown task: {task}. Available: {list(task_map.keys())}",
            )

        return await task_map[task](**kwargs)

    async def _initialize_transaction(self, amount: float, email: str, currency: str = "NGN", **kwargs) -> ConnectorResult:
        """Initialize transaction (returns authorization URL)."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/transactions/new", wait_until="networkidle")
            await self.fill_form({
                "input[name='amount']": str(int(amount * 100)),  # Paystack uses kobo/cents
                "input[name='email']": email,
                "select[name='currency']": currency,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".authorization-url, .result", timeout=15000)
            url = await self.page.text_content(".authorization-url, .result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"authorization_url": url})

        return await self._retry_operation(_task)

    async def _verify_transaction(self, reference: str, **kwargs) -> ConnectorResult:
        """Verify transaction by reference."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/transactions/{reference}", wait_until="networkidle")
            await self.page.wait_for_selector(".status", timeout=10000)
            status = await self.page.text_content(".status")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"status": status})

        return await self._retry_operation(_task)

    async def _create_transfer(self, amount: float, recipient_code: str, reason: str, **kwargs) -> ConnectorResult:
        """Create transfer to recipient."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/transfers/new", wait_until="networkidle")
            await self.fill_form({
                "input[name='amount']": str(int(amount * 100)),
                "input[name='recipient_code']": recipient_code,
                "input[name='reason']": reason,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _get_balance(self, **kwargs) -> ConnectorResult:
        """Get account balance."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/balance", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _create_customer(self, email: str, first_name: str, last_name: str, phone: str, **kwargs) -> ConnectorResult:
        """Create customer profile."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/customers/new", wait_until="networkidle")
            await self.fill_form({
                "input[name='email']": email,
                "input[name='first_name']": first_name,
                "input[name='last_name']": last_name,
                "input[name='phone']": phone,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _charge_card(self, amount: float, email: str, card_token: str, **kwargs) -> ConnectorResult:
        """Charge saved card."""
        async def _task():
            await self.page.goto(f"{self.LOGIN_URL}/charges/new", wait_until="networkidle")
            await self.fill_form({
                "input[name='amount']": str(int(amount * 100)),
                "input[name='email']": email,
                "input[name='card_token']": card_token,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class WaveConnector(AfricanConnector):
    """Wave (Senegal, Côte d'Ivoire, etc.)"""

    NAME = "wave"
    CATEGORY = "mobile_money"
    BASE_URL = "https://wave.com"
    LOGIN_URL = "https://wave.com/login"
    SUPPORTED_COUNTRIES = ["SN", "CI"]
    SUPPORTED_CURRENCIES = ["XOF"]
    REQUIRED_CREDENTIALS = ["phone", "pin"]

    async def authenticate(self) -> ConnectorResult:
        """Authenticate with Wave."""
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard, .home", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(
                    status=ConnectorStatus.AUTH_REQUIRED,
                    error="Login required - use phone/PIN for automated access",
                )

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "send_money": self._send_money,
            "request_money": self._request_money,
            "check_balance": self._check_balance,
            "transaction_history": self._transaction_history,
            "cash_out": self._cash_out,
        }

        if task not in task_map:
            return ConnectorResult(
                status=ConnectorStatus.ERROR,
                error=f"Unknown task: {task}. Available: {list(task_map.keys())}",
            )

        return await task_map[task](**kwargs)

    async def _send_money(self, phone: str, amount: float, **kwargs) -> ConnectorResult:
        """Send money to another Wave user."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/send", wait_until="networkidle")
            await self.fill_form({
                "input[name='phone']": phone,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".confirmation, .result", timeout=15000)
            result = await self.page.text_content(".confirmation, .result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _request_money(self, phone: str, amount: float, **kwargs) -> ConnectorResult:
        """Request money from another Wave user."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/request", wait_until="networkidle")
            await self.fill_form({
                "input[name='phone']": phone,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _check_balance(self, **kwargs) -> ConnectorResult:
        """Check wallet balance."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/balance", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _transaction_history(self, limit: int = 20, **kwargs) -> ConnectorResult:
        """Get transaction history."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/transactions?limit={limit}", wait_until="networkidle")
            await self.page.wait_for_selector(".transactions", timeout=10000)
            transactions = await self.page.text_content(".transactions")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"transactions": transactions})

        return await self._retry_operation(_task)

    async def _cash_out(self, agent_code: str, amount: float, **kwargs) -> ConnectorResult:
        """Cash out at agent."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/cashout", wait_until="networkidle")
            await self.fill_form({
                "input[name='agent_code']": agent_code,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)


class EcoCashConnector(AfricanConnector):
    """EcoCash (Zimbabwe)"""

    NAME = "ecocash"
    CATEGORY = "mobile_money"
    BASE_URL = "https://www.ecocash.co.zw"
    LOGIN_URL = "https://www.ecocash.co.zw/login"
    SUPPORTED_COUNTRIES = ["ZW"]
    SUPPORTED_CURRENCIES = ["ZWL", "USD", "ZiG"]
    REQUIRED_CREDENTIALS = ["phone", "pin"]

    async def authenticate(self) -> ConnectorResult:
        """Authenticate with EcoCash."""
        async def _auth():
            if not self.page:
                return ConnectorResult(status=ConnectorStatus.ERROR, error="Page not initialized")

            await self.page.goto(self.LOGIN_URL, wait_until="networkidle")
            try:
                await self.page.wait_for_selector(".dashboard, .home", timeout=5000)
                self.set_authenticated(True)
                return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"method": "session"})
            except Exception:
                return ConnectorResult(
                    status=ConnectorStatus.AUTH_REQUIRED,
                    error="Login required",
                )

        return await self._retry_operation(_auth)

    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        task_map = {
            "send_money": self._send_money,
            "pay_merchant": self._pay_merchant,
            "check_balance": self._check_balance,
            "buy_airtime": self._buy_airtime,
            "pay_bill": self._pay_bill,
        }

        if task not in task_map:
            return ConnectorResult(
                status=ConnectorStatus.ERROR,
                error=f"Unknown task: {task}. Available: {list(task_map.keys())}",
            )

        return await task_map[task](**kwargs)

    async def _send_money(self, phone: str, amount: float, **kwargs) -> ConnectorResult:
        """Send money to another EcoCash user."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/send-money", wait_until="networkidle")
            await self.fill_form({
                "input[name='phone']": phone,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _pay_merchant(self, merchant_code: str, amount: float, **kwargs) -> ConnectorResult:
        """Pay merchant via EcoCash."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/pay-merchant", wait_until="networkidle")
            await self.fill_form({
                "input[name='merchant_code']": merchant_code,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _check_balance(self, **kwargs) -> ConnectorResult:
        """Check wallet balance."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/balance", wait_until="networkidle")
            await self.page.wait_for_selector(".balance", timeout=10000)
            balance = await self.page.text_content(".balance")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"balance": balance})

        return await self._retry_operation(_task)

    async def _buy_airtime(self, phone: str, amount: float, **kwargs) -> ConnectorResult:
        """Buy airtime for self or other."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/buy-airtime", wait_until="networkidle")
            await self.fill_form({
                "input[name='phone']": phone,
                "input[name='amount']": str(amount),
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)

    async def _pay_bill(self, biller_code: str, amount: float, reference: str, **kwargs) -> ConnectorResult:
        """Pay bill (electricity, water, TV, etc.)."""
        async def _task():
            await self.page.goto(f"{self.BASE_URL}/pay-bill", wait_until="networkidle")
            await self.fill_form({
                "input[name='biller_code']": biller_code,
                "input[name='amount']": str(amount),
                "input[name='reference']": reference,
            }, "button[type='submit']")
            await self.page.wait_for_selector(".result", timeout=15000)
            result = await self.page.text_content(".result")
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"response": result})

        return await self._retry_operation(_task)