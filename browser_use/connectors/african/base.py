"""
Base classes for African website connectors.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional
from enum import Enum
import asyncio
import time


class ConnectorStatus(Enum):
    """Status of a connector operation."""
    SUCCESS = "success"
    FAILED = "failed"
    PARTIAL = "partial"
    TIMEOUT = "timeout"
    AUTH_REQUIRED = "auth_required"
    BLOCKED = "blocked"
    ERROR = "error"


@dataclass
class ConnectorConfig:
    """Configuration for a connector."""
    base_url: str
    username: Optional[str] = None
    password: Optional[str] = None
    api_key: Optional[str] = None
    extra_headers: dict = field(default_factory=dict)
    timeout: int = 30
    max_retries: int = 3
    headless: bool = True
    proxy: Optional[str] = None
    user_data_dir: Optional[str] = None
    custom_args: dict = field(default_factory=dict)


@dataclass
class ConnectorResult:
    """Result of a connector operation."""
    status: ConnectorStatus
    data: Any = None
    error: Optional[str] = None
    metadata: dict = field(default_factory=dict)
    execution_time: float = 0.0
    screenshots: list = field(default_factory=list)
    logs: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "status": self.status.value,
            "data": self.data,
            "error": self.error,
            "metadata": self.metadata,
            "execution_time": self.execution_time,
            "screenshots_count": len(self.screenshots),
            "logs": self.logs,
        }


class AfricanConnector(ABC):
    """
    Base class for all African website connectors.

    Provides common functionality for browser automation on African websites
    including authentication, error handling, retries, and logging.
    """

    # Override in subclasses
    NAME: str = "base"
    CATEGORY: str = "base"
    BASE_URL: str = ""
    LOGIN_URL: str = ""
    SUPPORTED_COUNTRIES: list = []
    SUPPORTED_CURRENCIES: list = []
    REQUIRED_CREDENTIALS: list = []  # e.g., ["username", "password"] or ["api_key"]

    def __init__(self, config: ConnectorConfig):
        self.config = config
        self.browser = None
        self.page = None
        self._authenticated = False
        self._session_data = {}

    @abstractmethod
    async def authenticate(self) -> ConnectorResult:
        """Authenticate with the service. Must be implemented by subclasses."""
        pass

    @abstractmethod
    async def execute_task(self, task: str, **kwargs) -> ConnectorResult:
        """Execute a specific task. Must be implemented by subclasses."""
        pass

    async def setup_browser(self, browser_instance=None):
        """Setup browser instance. Can be overridden for custom browser config."""
        if browser_instance:
            self.browser = browser_instance
        # Browser setup is handled by browser-use's Browser class
        # This is a placeholder for any connector-specific setup
        pass

    async def teardown(self):
        """Cleanup resources."""
        self._authenticated = False
        self._session_data = {}

    async def _retry_operation(self, operation, *args, **kwargs) -> ConnectorResult:
        """Execute an operation with retry logic."""
        last_error = None
        for attempt in range(self.config.max_retries):
            try:
                start_time = time.time()
                result = await operation(*args, **kwargs)
                result.execution_time = time.time() - start_time
                return result
            except Exception as e:
                last_error = str(e)
                if attempt < self.config.max_retries - 1:
                    await asyncio.sleep(2 ** attempt)  # Exponential backoff
                continue

        return ConnectorResult(
            status=ConnectorStatus.ERROR,
            error=f"Failed after {self.config.max_retries} attempts: {last_error}",
        )

    async def navigate(self, url: str, wait_until: str = "networkidle") -> ConnectorResult:
        """Navigate to a URL with error handling."""
        async def _navigate() -> ConnectorResult:
            if not self.page:
                return ConnectorResult(
                    status=ConnectorStatus.ERROR,
                    error="Page not initialized",
                )
            await self.page.goto(url, wait_until=wait_until, timeout=self.config.timeout * 1000)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"url": url})

        return await self._retry_operation(_navigate)

    async def wait_for_selector(self, selector: str, timeout: Optional[int] = None) -> ConnectorResult:
        """Wait for a selector to appear."""
        async def _wait() -> ConnectorResult:
            if not self.page:
                return ConnectorResult(
                    status=ConnectorStatus.ERROR,
                    error="Page not initialized",
                )
            timeout_ms = (timeout or self.config.timeout) * 1000
            await self.page.wait_for_selector(selector, timeout=timeout_ms)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"selector": selector})

        return await self._retry_operation(_wait)

    async def fill_form(self, fields: dict, submit_selector: Optional[str] = None) -> ConnectorResult:
        """Fill form fields and optionally submit."""
        async def _fill() -> ConnectorResult:
            if not self.page:
                return ConnectorResult(
                    status=ConnectorStatus.ERROR,
                    error="Page not initialized",
                )
            for selector, value in fields.items():
                await self.page.fill(selector, value)
            if submit_selector:
                await self.page.click(submit_selector)
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data={"fields_filled": list(fields.keys())})

        return await self._retry_operation(_fill)

    async def extract_data(self, selectors: dict) -> ConnectorResult:
        """Extract data from page using selectors."""
        async def _extract() -> ConnectorResult:
            if not self.page:
                return ConnectorResult(
                    status=ConnectorStatus.ERROR,
                    error="Page not initialized",
                )
            data = {}
            for key, selector in selectors.items():
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        data[key] = await element.text_content()
                    else:
                        data[key] = None
                except Exception:
                    data[key] = None
            return ConnectorResult(status=ConnectorStatus.SUCCESS, data=data)

        return await self._retry_operation(_extract)

    async def take_screenshot(self, name: str = "screenshot") -> ConnectorResult:
        """Take a screenshot of the current page."""
        async def _screenshot() -> ConnectorResult:
            if not self.page:
                return ConnectorResult(
                    status=ConnectorStatus.ERROR,
                    error="Page not initialized",
                )
            screenshot_bytes = await self.page.screenshot(full_page=True)
            return ConnectorResult(
                status=ConnectorStatus.SUCCESS,
                data={"screenshot_name": name},
                metadata={"screenshot_bytes": screenshot_bytes},
            )

        return await self._retry_operation(_screenshot)

    def log(self, message: str, level: str = "info"):
        """Add a log entry."""
        self._session_data.setdefault("logs", []).append({
            "timestamp": time.time(),
            "level": level,
            "message": message,
        })

    def is_authenticated(self) -> bool:
        """Check if authenticated."""
        return self._authenticated

    def set_authenticated(self, value: bool = True):
        """Set authentication status."""
        self._authenticated = value

    def get_session_data(self, key: str, default=None):
        """Get session data."""
        return self._session_data.get(key, default)

    def set_session_data(self, key: str, value: Any):
        """Set session data."""
        self._session_data[key] = value

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.teardown()