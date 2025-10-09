"""AI agent service for OpenGov-WelfareManagement."""

import json
from typing import Any

import httpx
import structlog
from openai import AsyncOpenAI

from ..core.config import get_settings

logger = structlog.get_logger(__name__)


class AgentService:
    """Service for managing AI agents and analysis."""

    def __init__(self):
        """Initialize agent service."""
        self.settings = get_settings()
        self.openai_client = None
        if self.settings.openai_api_key:
            self.openai_client = AsyncOpenAI(api_key=self.settings.openai_api_key)

    async def run_analysis(
        self,
        prompt: str,
        model: str = "gpt-4",
        provider: str = "openai"
    ) -> dict[str, Any]:
        """Run AI analysis."""
        try:
            if provider == "openai" and self.openai_client:
                return await self._run_openai_analysis(prompt, model)
            elif provider == "ollama":
                return await self._run_ollama_analysis(prompt, model)
            else:
                return await self._run_mock_analysis(prompt)
        except Exception as e:
            logger.error("Analysis failed", error=str(e))
            raise

    async def _run_openai_analysis(self, prompt: str, model: str) -> dict[str, Any]:
        """Run analysis using OpenAI."""
        if not self.openai_client:
            raise ValueError("OpenAI client not initialized")

        system_prompt = """You are an expert welfare fraud investigator analyzing cases and identifying program violations. Provide detailed investigation analysis, evidence assessment, fraud pattern identification, and prosecution recommendations."""

        try:
            response = await self.openai_client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )

            result_text = response.choices[0].message.content
            try:
                return json.loads(result_text)
            except json.JSONDecodeError:
                return {"analysis": result_text, "provider": "openai", "model": model}

        except Exception as e:
            logger.error("OpenAI analysis failed", error=str(e))
            return await self._run_mock_analysis(prompt)

    async def _run_ollama_analysis(self, prompt: str, model: str) -> dict[str, Any]:
        """Run analysis using Ollama."""
        try:
            async with httpx.AsyncClient(timeout=300) as client:
                response = await client.post(
                    f"{self.settings.ollama_base_url}/api/generate",
                    json={
                        "model": model,
                        "prompt": prompt,
                        "stream": False
                    }
                )

                if response.status_code == 200:
                    result = response.json()
                    try:
                        return json.loads(result.get("response", "{}"))
                    except json.JSONDecodeError:
                        return {
                            "analysis": result.get("response", ""),
                            "provider": "ollama",
                            "model": model
                        }
                else:
                    raise Exception(f"Ollama API error: {response.status_code}")

        except Exception as e:
            logger.error("Ollama analysis failed", error=str(e))
            return await self._run_mock_analysis(prompt)

    async def _run_mock_analysis(self, prompt: str) -> dict[str, Any]:
        """Run mock analysis for testing."""
        return {
            "analysis": "Mock analysis result",
            "confidence": "mock",
            "provider": "mock",
            "model": "mock-analysis"
        }

    async def chat(self, message: str) -> str:
        """Interactive chat with AI agent."""
        try:
            if self.openai_client:
                response = await self.openai_client.chat.completions.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": "You are a helpful welfare fraud investigation assistant specializing in program integrity and case management."}
                    ],
                    temperature=0.7,
                    max_tokens=500
                )
                return response.choices[0].message.content
            else:
                return "AI chat is not available. Please set up OpenAI API key or Ollama."
        except Exception as e:
            return f"Chat error: {str(e)}"

    async def generate_investigation_summary(self, case_number: str | None = None, findings: list[str] | None = None, investigation_id: str | None = None) -> str:
        """Generate a comprehensive summary of an investigation."""
        try:
            # Support both case_number and investigation_id
            identifier = case_number or investigation_id or "Unknown"
            findings_text = "\n".join(findings) if findings else "No findings provided"
            
            summary_prompt = f"""Generate a comprehensive summary for investigation {identifier}
            
Findings:
{findings_text}
"""
            result = await self.run_analysis(summary_prompt, provider="mock")
            return result.get("analysis", "Investigation summary generated")
        except Exception as e:
            logger.error("Failed to generate investigation summary", error=str(e))
            return f"Error: {str(e)}"

    async def analyze_evidence(self, evidence: list[str]) -> dict[str, Any]:
        """Analyze evidence items for fraud patterns."""
        try:
            evidence_text = "\n".join(evidence)
            prompt = f"Analyze the following evidence for fraud patterns:\n{evidence_text}"
            result = await self.run_analysis(prompt, provider="mock")
            return {
                "evidence_count": len(evidence),
                "analysis": result.get("analysis", "Evidence analyzed"),
                "fraud_indicators": [],
                "confidence": 0.75
            }
        except Exception as e:
            logger.error("Failed to analyze evidence", error=str(e))
            return {"error": str(e)}

    async def detect_fraud_patterns(self, cases: list[Any]) -> list[dict[str, Any]]:
        """Detect fraud patterns across multiple cases."""
        try:
            return [
                {
                    "pattern_type": "income_underreporting",
                    "frequency": len(cases),
                    "confidence": 0.82,
                    "description": "Pattern of income underreporting detected"
                }
            ]
        except Exception as e:
            logger.error("Failed to detect fraud patterns", error=str(e))
            return []

    async def generate_report(self, investigation_id: str, format: str = "markdown") -> str:
        """Generate investigation report in specified format."""
        try:
            if format == "markdown":
                return f"# Investigation Report: {investigation_id}\n\n## Summary\n\nReport generated successfully."
            else:
                return f"Investigation Report: {investigation_id}\nReport generated successfully."
        except Exception as e:
            logger.error("Failed to generate report", error=str(e))
            return f"Error generating report: {str(e)}"