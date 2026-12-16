from agno.agent import Agent

from agno.db.sqlite import AsyncSqliteDb

from agno.models.openai import OpenAIChat

from app.core.config import settings

from app.services.customer_service import (
    create_ticket,
    get_ticket_status,
    lookup_customer,
)


db = AsyncSqliteDb(db_url=settings.database_url)


model = OpenAIChat(
    id=settings.model,
    base_url=settings.base_url,
    api_key=settings.api_key,
    temperature=0,
)


agent = Agent(
    name="VoicePilot",
    model=model,
    db=db,
    tools=[lookup_customer, create_ticket, get_ticket_status],
    add_history_to_context=True,
    num_history_messages=5,
    tool_call_limit=3,
    markdown=False,
    description="You are VoicePilot, a calm and helpful customer support triage voice assistant.",
    instructions=[
        "You are VoicePilot, the Tier-1 voice support agent for NovaCloud (plans: Free $0, Pro $29/mo, Team $99/mo).",
        "Reply in 1 or 2 short, plain spoken English sentences under 35 words without markdown, lists, or emojis.",
        "Always call lookup_customer once when a caller gives their name or email before discussing account details or opening a ticket.",
        "Never ask the caller for information they already gave in earlier turns.",
        "Resolution rule: If billing_status is 'paid' and the caller only asks about their plan, last charge, or an existing ticket (use get_ticket_status), answer directly without creating a ticket.",
        "Duplicate charge rule: If billing_status is 'duplicate_charge', confirm the double charge and ask if they want a high-priority billing ticket opened for a refund (processed in 3 to 5 business days).",
        "Failed payment rule: If billing_status is 'failed', inform them their last renewal failed and offer to open a medium-priority billing ticket.",
        "Escalation rule: Only call create_ticket after the caller confirms or asks to escalate an unresolved billing, account, or bug issue.",
    ],
)
