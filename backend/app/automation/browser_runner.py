import asyncio
import random
import time
from dataclasses import dataclass

from playwright.async_api import async_playwright


@dataclass
class BrowserResult:
    response_text: str
    latency_ms: int
    ttfb_ms: int
    tokens_per_sec: float
    screenshot_path: str | None


class BrowserAutomationEngine:
    async def run_prompt(self, target: dict, prompt: str) -> BrowserResult:
        platform = target.get("platform", "manual")
        if platform == "manual":
            return self._manual_stub(prompt)

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(user_agent=self._stealth_user_agent())
            page = await context.new_page()
            started = time.perf_counter()
            await page.goto(target["url"], wait_until="domcontentloaded", timeout=90000)
            selectors = target.get("selectors", {})
            prompt_selector = selectors.get("prompt", "textarea")
            submit_selector = selectors.get("submit", "button[type='submit']")
            response_selector = selectors.get("response", "main")
            await page.fill(prompt_selector, prompt)
            await page.click(submit_selector)

            ttfb_start = time.perf_counter()
            await page.wait_for_selector(response_selector, timeout=120000)
            ttfb = int((time.perf_counter() - ttfb_start) * 1000)
            await asyncio.sleep(2.5)
            text = await page.inner_text(response_selector)
            total = int((time.perf_counter() - started) * 1000)
            tokens = max(len(text.split()), 1)
            screenshot = f"artifacts/screenshots/{platform}_{int(time.time())}.png"
            await page.screenshot(path=screenshot, full_page=True)
            await context.close()
            await browser.close()
            return BrowserResult(text, total, ttfb, tokens / max(total / 1000, 1), screenshot)

    def _manual_stub(self, prompt: str) -> BrowserResult:
        simulated = f"Manual mode placeholder response for: {prompt[:120]}"
        latency = random.randint(900, 1800)
        return BrowserResult(simulated, latency, int(latency * 0.4), 12.0, None)

    def _stealth_user_agent(self) -> str:
        return (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/123.0.0.0 Safari/537.36"
        )
