"""
Database Schemas for Midwife Education Store

Each Pydantic model represents a MongoDB collection. The collection name
is the lowercase of the class name (e.g., Course -> "course").
"""

from typing import List, Optional
from pydantic import BaseModel, Field, HttpUrl, EmailStr


class Course(BaseModel):
    """
    Courses collection schema
    Collection: "course"
    """
    title: str = Field(..., description="Course title")
    subtitle: Optional[str] = Field(None, description="Short supporting line")
    description: Optional[str] = Field(None, description="Detailed description")
    price: float = Field(..., ge=0, description="Price in USD")
    level: Optional[str] = Field(None, description="Beginner / Intermediate / Advanced")
    duration: Optional[str] = Field(None, description="Total duration, e.g., '4h 30m'")
    format: Optional[str] = Field("eLearning", description="Format such as eLearning, Webinar, Cohort")
    image_url: Optional[HttpUrl] = Field(None, description="Cover image URL")
    tags: List[str] = Field(default_factory=list, description="Searchable tags")
    published: bool = Field(True, description="Whether visible in storefront")


class Ebook(BaseModel):
    """
    Ebooks collection schema
    Collection: "ebook"
    """
    title: str = Field(..., description="eBook title")
    subtitle: Optional[str] = Field(None, description="Short supporting line")
    description: Optional[str] = Field(None, description="Detailed description")
    price: float = Field(..., ge=0, description="Price in USD")
    pages: Optional[int] = Field(None, ge=1, description="Number of pages")
    file_url: Optional[HttpUrl] = Field(None, description="Download URL (if fulfilled externally)")
    image_url: Optional[HttpUrl] = Field(None, description="Cover image URL")
    tags: List[str] = Field(default_factory=list, description="Searchable tags")
    published: bool = Field(True, description="Whether visible in storefront")


class OrderItem(BaseModel):
    product_id: str = Field(..., description="ID of the product document")
    product_type: str = Field(..., pattern="^(course|ebook)$", description="Type of product")
    quantity: int = Field(1, ge=1, description="Quantity")
    title: Optional[str] = Field(None, description="Cached title for convenience")
    price: Optional[float] = Field(None, description="Cached unit price at time of order")


class Order(BaseModel):
    """
    Orders collection schema
    Collection: "order"
    """
    customer_name: str = Field(..., min_length=2)
    customer_email: EmailStr
    items: List[OrderItem]
    notes: Optional[str] = Field(None)
    status: str = Field("pending", description="pending | paid | fulfilled | cancelled")
    total: Optional[float] = Field(None, ge=0, description="Computed total")
