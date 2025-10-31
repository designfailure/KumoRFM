"""
Gradio UI for KumoRFM Agent
"""

from typing import List, Tuple

import gradio as gr

from ..agent.kumorfm_agent import KumoRFMAgent
from ..kumo.core import KumoRFM
from ..utils.config import config
from ..utils.logger import app_logger as logger


class GradioKumoRFMApp:
    """
    Gradio-based UI for KumoRFM Agent

    Provides an interactive chat interface for communicating with
    the KumoRFM agent and executing RF operations.
    """

    def __init__(self):
        """Initialize Gradio application"""
        logger.info("Initializing Gradio KumoRFM App...")

        # Initialize KumoRFM and Agent
        self.kumorfm = KumoRFM()
        self.agent = KumoRFMAgent(kumorfm=self.kumorfm)

        # Connect to device
        try:
            self.kumorfm.connect()
        except Exception as e:
            logger.warning(f"Could not connect to device: {e}")

        # Create interface
        self.app = self._create_interface()

        logger.info("Gradio App initialized")

    def chat_handler(
        self, message: str, history: List[Tuple[str, str]]
    ) -> Tuple[str, List[Tuple[str, str]]]:
        """
        Handle chat interaction

        Args:
            message: User message
            history: Chat history

        Returns:
            Tuple of (empty string for input box, updated history)
        """
        if not message.strip():
            return "", history

        logger.info(f"Chat message received: {message[:50]}...")

        # Get agent response
        response = self.agent.chat(message)

        # Update history
        history.append((message, response))

        return "", history

    def get_status(self) -> str:
        """Get system status as formatted string"""
        status = self.agent.get_system_status()

        status_text = "## 📊 KumoRFM System Status\n\n"

        # KumoRFM Status
        kumorfm_status = status.get("kumorfm", {})
        connected = kumorfm_status.get("connected", False)

        status_text += f"**Povezava**: {'✅ Povezano' if connected else '❌ Ni povezano'}\n\n"

        # Features
        features = kumorfm_status.get("features", {})
        status_text += "**Funkcionalnosti**:\n"
        for feature, enabled in features.items():
            icon = "✅" if enabled else "❌"
            feature_name = feature.replace("_", " ").title()
            status_text += f"- {icon} {feature_name}\n"

        # Agent Status
        agent_status = status.get("agent", {})
        status_text += f"\n**Agent Model**: {agent_status.get('model', 'N/A')}\n"
        status_text += (
            f"**Conversation Length**: {agent_status.get('conversation_length', 0)}\n"
        )
        status_text += f"**Available Tools**: {len(agent_status.get('available_tools', []))}\n"

        return status_text

    def clear_chat(self) -> List:
        """Clear chat history"""
        self.agent.reset_conversation()
        logger.info("Chat history cleared")
        return []

    def quick_action_scan(self) -> str:
        """Quick action: Scan FM band"""
        message = "Skeniraj FM pas (88-108 MHz) in mi povej, kateri signali so najmočnejši."
        response = self.agent.chat(message)
        return f"**Zahteva**: {message}\n\n**Odgovor**:\n{response}"

    def quick_action_status(self) -> str:
        """Quick action: Get status"""
        return self.get_status()

    def _create_interface(self) -> gr.Blocks:
        """Create Gradio interface"""

        with gr.Blocks(
            theme=gr.themes.Soft(primary_hue="blue", secondary_hue="cyan"),
            title="KumoRFM Agent",
            css="""
            .header {text-align: center; margin-bottom: 20px;}
            .status-box {border: 1px solid #ddd; padding: 15px; border-radius: 5px;}
            """,
        ) as app:
            # Header
            gr.Markdown(
                """
                # 🛰️ KumoRFM Agent Assistant
                ### Inteligentni agent za upravljanje RF sistemov

                Postavi vprašanje ali zahtevaj operacijo v naravnem jeziku!
                """,
                elem_classes="header",
            )

            with gr.Row():
                # Left column: Chat
                with gr.Column(scale=2):
                    chatbot = gr.Chatbot(
                        label="💬 Klepet z Agentom",
                        height=500,
                        show_copy_button=True,
                        avatar_images=(None, "🤖"),
                    )

                    with gr.Row():
                        msg_input = gr.Textbox(
                            label="Vaše sporočilo",
                            placeholder="Npr: 'Skeniraj frekvence od 100 do 200 MHz'",
                            lines=2,
                            scale=4,
                        )

                    with gr.Row():
                        submit_btn = gr.Button("📤 Pošlji", variant="primary", scale=2)
                        clear_btn = gr.Button("🗑️ Počisti", scale=1)

                    # Examples
                    gr.Examples(
                        examples=[
                            "Skeniraj frekvence med 88 in 108 MHz",
                            "Prikaži status KumoRFM sistema",
                            "Nastavi frekvenco na 100 MHz",
                            "Poišči optimalno frekvenco v območju 200-300 MHz",
                            "Kaj je trenutno stanje naprave?",
                        ],
                        inputs=msg_input,
                        label="💡 Primeri zahtev",
                    )

                # Right column: Status & Actions
                with gr.Column(scale=1):
                    gr.Markdown("### ⚙️ Sistem")

                    status_display = gr.Markdown(
                        value=self.get_status(), elem_classes="status-box"
                    )

                    refresh_status_btn = gr.Button("🔄 Osveži Status", size="sm")

                    gr.Markdown("### 🚀 Hitre Akcije")

                    scan_fm_btn = gr.Button("📻 Skeniraj FM Pas", size="sm")
                    quick_result = gr.Markdown(label="Rezultat")

                    gr.Markdown("### ℹ️ Informacije")
                    gr.Markdown(
                        """
                        **Funkcionalnosti**:
                        - 📡 Skeniranje frekvenc
                        - 📊 Analiza signalov
                        - 🎚️ Upravljanje frekvenc
                        - 🔧 Kontrola naprav

                        **Navodila**:
                        1. Vnesi zahtevo v naraven slovenščini
                        2. Agent bo izvršil ustrezne operacije
                        3. Rezultati bodo prikazani v klepetu
                        """
                    )

            # Event handlers
            def submit_message(message, history):
                return self.chat_handler(message, history)

            # Submit on button click
            submit_btn.click(
                fn=submit_message,
                inputs=[msg_input, chatbot],
                outputs=[msg_input, chatbot],
            )

            # Submit on Enter key
            msg_input.submit(
                fn=submit_message,
                inputs=[msg_input, chatbot],
                outputs=[msg_input, chatbot],
            )

            # Clear chat
            clear_btn.click(fn=self.clear_chat, outputs=[chatbot])

            # Quick actions
            scan_fm_btn.click(fn=self.quick_action_scan, outputs=[quick_result])

            # Refresh status
            refresh_status_btn.click(fn=self.get_status, outputs=[status_display])

            # Footer
            gr.Markdown(
                """
                ---
                **KumoRFM Agent** v1.0.0 | Powered by Gradio + LangChain + OpenAI
                """,
                elem_classes="header",
            )

        return app

    def launch(
        self,
        server_name: str = None,
        server_port: int = None,
        share: bool = None,
        **kwargs,
    ):
        """
        Launch Gradio application

        Args:
            server_name: Server name/IP
            server_port: Server port
            share: Create public share link
            **kwargs: Additional Gradio launch parameters
        """
        # Use config defaults if not specified
        server_name = server_name or config.gradio.server_name
        server_port = server_port or config.gradio.server_port
        share = share if share is not None else config.gradio.share

        logger.info(
            f"Launching Gradio app on {server_name}:{server_port} (share={share})"
        )

        # Launch app
        self.app.launch(
            server_name=server_name,
            server_port=server_port,
            share=share,
            **kwargs,
        )

    def close(self):
        """Cleanup resources"""
        logger.info("Closing Gradio app...")
        if self.kumorfm:
            self.kumorfm.disconnect()
