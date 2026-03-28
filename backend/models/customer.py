"""Customer models."""

from pydantic import BaseModel, Field


class Address(BaseModel):
    street: str
    city: str
    state: str = Field(min_length=2, max_length=2)
    zip: str = Field(pattern=r"^\d{5}$")

    def formatted(self) -> str:
        return f"{self.street}, {self.city}, {self.state} {self.zip}"


class Customer(BaseModel):
    customer_id: str
    name: str
    allergies: list[str] = Field(default_factory=list)
    dietary_preferences: list[str] = Field(default_factory=list)
    delivery_address: Address
    contact_phone: str | None = None
