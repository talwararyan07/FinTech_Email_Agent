import autogen
from app.core.config import settings
from app.models.invoice import Invoice
from app.core.logger import logger

def create_email_content(invoice: Invoice) -> str:
    """Uses AutoGen to orchestrate multiple agents to draft an escalation email."""
    if invoice.tone_stage == 0:
        return ""
    if invoice.tone_stage == 5:
        logger.info("Manual review required, skipping email generation.", extra={"invoice_id": invoice.id})
        return "MANUAL_REVIEW_REQUIRED"
        
    config_list = [
        {
            "model": "llama-3.3-70b-versatile",
            "api_key": settings.GROQ_API_KEY,
            "base_url": "https://api.groq.com/openai/v1"
        }
    ]
    
    llm_config = {
        "config_list": config_list,
        "temperature": 0.2,
        "cache_seed": None,
    }
    
    analyst = autogen.AssistantAgent(
        name="DataAnalyst",
        system_message="You are a meticulous data analyst. You review invoice details and summarize the debt situation clearly. Do not write the email yourself.",
        llm_config=llm_config,
    )
    
    drafter = autogen.AssistantAgent(
        name="CollectionsSpecialist",
        system_message=f"""You are a Collections Specialist. Your job is to draft a collection email.
        The escalation tone stage is {invoice.tone_stage} (1=Polite, 2=Firm, 3=Urgent, 4=Final Notice).
        Always be professional. Ensure the exact amount due and due date are included.""",
        llm_config=llm_config,
    )
    
    reviewer = autogen.AssistantAgent(
        name="ComplianceReviewer",
        system_message="""You are a Compliance Reviewer. You check the drafted email to ensure:
        1. It is legally compliant and does not make unauthorized threats.
        2. It matches the required tone stage accurately.
        If approved, respond strictly with 'APPROVED: <email content>'. If not, ask for a rewrite.""",
        llm_config=llm_config,
    )
    
    user_proxy = autogen.UserProxyAgent(
        name="SystemProxy",
        human_input_mode="NEVER",
        max_consecutive_auto_reply=3,
        is_termination_msg=lambda x: x.get("content", "").startswith("APPROVED:"),
        code_execution_config=False
    )
    
    chat_message = f"""
    Please draft an email for client {invoice.client_name}.
    Invoice ID: {invoice.id}
    Amount Due: ${invoice.amount_due}
    Due Date: {invoice.due_date}
    Days Overdue: {invoice.days_overdue}
    Tone Stage: {invoice.tone_stage}
    """
    
    try:
        groupchat = autogen.GroupChat(
            agents=[user_proxy, analyst, drafter, reviewer], 
            messages=[], 
            max_round=6
        )
        manager = autogen.GroupChatManager(groupchat=groupchat, llm_config=llm_config)
        
        user_proxy.initiate_chat(manager, message=chat_message)
        
        for msg in reversed(groupchat.messages):
            content = msg.get("content", "")
            if content.startswith("APPROVED:"):
                return content.replace("APPROVED:", "").strip()
                
        return groupchat.messages[-1]["content"]
    except Exception as e:
        logger.error("Agent generation failed", extra={"invoice_id": invoice.id, "error": str(e)})
        return f"System Error: Could not generate email for invoice {invoice.id}."
