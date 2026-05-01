"""
Agency OS V3.0 — Ödeme İşlemleri Skill'i
==========================================
Stripe üzerinden ödeme linkleri oluşturur.
Sales ajanı tarafından kullanılır.
"""

import os
from crewai.tools import tool


@tool("Create Payment Link")
def create_payment_link(customer_email: str, customer_name: str, project_description: str) -> str:
    """
    Müşteri için Stripe ödeme linki oluşturur.
    Kullanım: customer_email (müşteri e-postası), customer_name (müşteri adı),
              project_description (proje açıklaması)
    """
    try:
        import stripe
        
        api_key = os.environ.get("STRIPE_SECRET_KEY")
        if not api_key:
            return "Hata: STRIPE_SECRET_KEY bulunamadı!"
        
        stripe.api_key = api_key
        price_id = os.environ.get("STRIPE_PRICE_ID")

        if price_id:
            line_item_price = price_id
        else:
            # Varsayılan ₺5.000 dinamik oluştur
            product = stripe.Product.create(
                name=f"Agency OS — {project_description[:80]}",
                description=f"{customer_name} için özel yazılım geliştirme projesi",
                metadata={
                    "customer_email": customer_email,
                    "customer_name": customer_name,
                }
            )
            price = stripe.Price.create(
                product=product.id,
                unit_amount=500000,
                currency="try",
            )
            line_item_price = price.id

        payment_link = stripe.PaymentLink.create(
            line_items=[{"price": line_item_price, "quantity": 1}],
            metadata={
                "customer_email": customer_email,
                "customer_name": customer_name,
                "project_description": project_description[:500],
            },
            after_completion={
                "type": "redirect",
                "redirect": {"url": "https://agencyos.studio/tesekkurler?session_id={CHECKOUT_SESSION_ID}"}
            },
            allow_promotion_codes=True,
        )

        return f"✅ Ödeme linki oluşturuldu!\n💳 Link: {payment_link.url}\nBu linki müşteriye gönderebilirsiniz."

    except Exception as e:
        return f"Hata: Ödeme linki oluşturulamadı. Detay: {str(e)}"
