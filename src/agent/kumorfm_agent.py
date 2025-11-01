"""
KumoRFM Agent - Main conversational agent
"""

from pathlib import Path
from typing import Any, Dict, List, Optional

from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain.memory import ConversationBufferMemory
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI

from ..kumo.core import KumoRFM
from ..tools.kumorfm_tools import create_kumorfm_tools
from ..utils.config import config
from ..utils.logger import app_logger as logger


class KumoRFMAgent:
    """
    Main KumoRFM conversational agent

    Handles natural language interaction with KumoRFM system,
    manages conversation context, and executes RF operations.
    """

    def __init__(
        self,
        kumorfm: Optional[KumoRFM] = None,
        xls_processor: Optional[Any] = None,
        prediction_engine: Optional[Any] = None,
        custom_config: Optional[Dict] = None
    ):
        """
        Initialize KumoRFM Agent

        Args:
            kumorfm: KumoRFM instance (creates new if None)
            xls_processor: XLS data processor (optional)
            prediction_engine: Prediction engine (optional)
            custom_config: Optional custom configuration
        """
        logger.info("Initializing KumoRFM Agent...")

        # Configuration
        self.config = custom_config or config

        # KumoRFM Core
        self.kumorfm = kumorfm or KumoRFM()

        # XLS Analysis components
        self.xls_processor = xls_processor
        self.prediction_engine = prediction_engine

        # Initialize LLM
        self.llm = self._create_llm()

        # Create tools (with optional XLS support)
        self.tools = create_kumorfm_tools(
            self.kumorfm,
            xls_processor=self.xls_processor,
            prediction_engine=self.prediction_engine
        )

        # Load system prompt
        self.system_prompt = self._load_system_prompt()

        # Create agent
        self.agent_executor = self._create_agent()

        # Conversation history
        self.conversation_history: List[Dict[str, str]] = []

        logger.info(f"KumoRFM Agent initialized successfully with {len(self.tools)} tools")

    def _create_llm(self):
        """Create LLM instance"""
        llm_config = self.config.llm

        if llm_config.provider == "openai":
            return ChatOpenAI(
                model=llm_config.model,
                temperature=llm_config.temperature,
                max_tokens=llm_config.max_tokens,
                api_key=llm_config.openai_api_key,
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {llm_config.provider}")

    def _load_system_prompt(self) -> str:
        """Load system prompt from file"""
        prompt_path = Path("data/prompts/system_prompt.txt")

        if prompt_path.exists():
            with open(prompt_path, "r", encoding="utf-8") as f:
                return f.read()
        else:
            logger.warning("System prompt file not found, using default")
            return """Ti si KumoRFM Assistant, strokovni AI agent za upravljanje RF sistemov.
            Pomagaj uporabnikom s skeniranjem frekvenc, monitoringom signalov in analizo."""

    def _create_agent(self) -> AgentExecutor:
        """Create LangChain agent executor"""
        # Create prompt template
        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", self.system_prompt),
                MessagesPlaceholder(variable_name="chat_history", optional=True),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )

        # Create agent
        agent = create_openai_tools_agent(self.llm, self.tools, prompt)

        # Create executor
        agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=self.config.agent.verbose,
            max_iterations=self.config.agent.max_iterations,
            handle_parsing_errors=True,
        )

        return agent_executor

    def chat(
        self, message: str, stream: bool = False
    ) -> str:
        """
        Process user message and generate response

        Args:
            message: User message
            stream: Whether to stream response (not yet implemented)

        Returns:
            Agent response
        """
        logger.info(f"Processing message: {message[:100]}...")

        try:
            # Prepare chat history for context
            chat_history = []
            for entry in self.conversation_history[
                -self.config.agent.max_history :
            ]:
                if entry["role"] == "user":
                    chat_history.append(HumanMessage(content=entry["content"]))
                elif entry["role"] == "assistant":
                    chat_history.append(AIMessage(content=entry["content"]))

            # Execute agent
            result = self.agent_executor.invoke(
                {"input": message, "chat_history": chat_history}
            )

            response = result.get("output", "Oprostite, nisem mogel obdelati zahteve.")

            # Update conversation history
            self.conversation_history.append({"role": "user", "content": message})
            self.conversation_history.append(
                {"role": "assistant", "content": response}
            )

            logger.info(f"Response generated: {response[:100]}...")

            return response

        except Exception as e:
            logger.error(f"Error in chat: {e}", exc_info=True)
            return f"Prišlo je do napake pri obdelavi zahteve: {str(e)}"

    def reset_conversation(self):
        """Reset conversation history"""
        self.conversation_history = []
        logger.info("Conversation history reset")

    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get conversation history"""
        return self.conversation_history.copy()

    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        return {
            "agent": {
                "model": self.config.llm.model,
                "conversation_length": len(self.conversation_history),
                "available_tools": [tool.name for tool in self.tools],
            },
            "kumorfm": self.kumorfm.get_status(),
        }

    def __repr__(self) -> str:
        return (
            f"KumoRFMAgent(model={self.config.llm.model}, "
            f"tools={len(self.tools)}, "
            f"history={len(self.conversation_history)})"
        )
