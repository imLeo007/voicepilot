from sqlalchemy import select

from app.core.database import AsyncSessionLocal

from app.models.customer import Customer

from app.models.tickets import Ticket


async def lookup_customer(identifier: str) -> str:
    """Look up a customer's account, subscription plan, billing status, and latest ticket.

    Args:
        identifier: The customer's email address or full/first name.
    """

    clean = identifier.strip()

    if not clean:
        return "Please provide a customer name or email address."

    async with AsyncSessionLocal() as db:
        if "@" in clean:
            stmt = select(Customer).where(Customer.email.ilike(clean)).limit(1)

        else:
            stmt = select(Customer).where(Customer.name.ilike(f"%{clean}%")).limit(1)

        customer = (await db.execute(stmt)).scalar_one_or_none()

        if not customer:
            return f"No customer found matching '{clean}'."

        ticket_stmt = (
            select(Ticket)
            .where(Ticket.customer_email == customer.email)
            .order_by(Ticket.id.desc())
            .limit(1)
        )

        latest_ticket = (await db.execute(ticket_stmt)).scalar_one_or_none()

        ticket_info = (
            f"Latest ticket: #{latest_ticket.id} ({latest_ticket.status}, {latest_ticket.priority} priority - {latest_ticket.summary})."
            if latest_ticket
            else "No existing support tickets."
        )

        return (
            f"Customer: {customer.name} ({customer.email}) | "
            f"Plan: {customer.plan} | Billing status: {customer.billing_status} | "
            f"Last charge: ${customer.last_charge} | {ticket_info}"
        )


async def create_ticket(
    customer_email: str,
    category: str,
    priority: str,
    summary: str,
) -> str:
    """Create a new support ticket for a verified customer.

    Args:
        customer_email: Verified email address of the customer.
        category: Issue type, one of 'billing', 'account', or 'bug'.
        priority: Urgency level, one of 'low', 'medium', or 'high'.
        summary: Short one-sentence description of the issue.
    """

    clean_email = customer_email.strip().lower()
    
    clean_category = category.strip().lower()
    
    clean_priority = priority.strip().lower()

    if clean_category not in {"billing", "account", "bug"}:
        clean_category = "general"
    
    if clean_priority not in {"low", "medium", "high"}:
        clean_priority = "medium"

    async with AsyncSessionLocal() as db:
        customer = await db.get(Customer, clean_email)
    
        if not customer:
            return f"Cannot create ticket: no customer account exists for {clean_email}."

        ticket = Ticket(
            customer_email=customer.email,
            category=clean_category,
            priority=clean_priority,
            summary=summary.strip(),
        )
    
        db.add(ticket)
    
        await db.commit()
    
        await db.refresh(ticket)

        return (
            f"Created ticket #{ticket.id} with {ticket.priority} priority "
            f"under {ticket.category} for {customer.email}."
        )


async def get_ticket_status(ticket_id: int) -> str:
    """Check the current status and details of an existing support ticket by ID.

    Args:
        ticket_id: Numeric ID of the support ticket.
    """
    
    async with AsyncSessionLocal() as db:
    
        ticket = await db.get(Ticket, ticket_id)
    
        if not ticket:
            return f"No support ticket found with ID {ticket_id}."

        return (
            f"Ticket #{ticket.id} is currently {ticket.status} "
            f"({ticket.priority} priority, {ticket.category}): {ticket.summary}"
        )
    