# Knowledge gaps — RESOLVED (8 Dec 2026)

Source: "Master Content Document _ SCINQ.pdf". This file is NOT loaded into the bot (only `knowledge/` is).

**Sources used**
- **[SCINQ]** = answers from the SCINQ team, 8 Dec 2026. These win over everything else.
- **[Site]** = scinq.in product pages, Shipping & Returns, Track My Order (checked 8 Dec 2026).
- **[Shopify]** = live store data.
- **[Project]** = SCINQ Marketing project docs.

Each answer below can go into `knowledge/` as written. Section 3 lists the places where the website still disagrees with SCINQ's answers.

---

## 1. Conflicts in the PDF

| Topic | Final answer for the bot | Source |
|---|---|---|
| Support email | **support@scinq.in** | Site, Shopify |
| Day cream name | **Dew Defence Day Cream With Neurobiox™** | Site, Shopify |
| Night cream name | **Calm Essence Night Cream With Neurophroline™** (never "Stress Reverse") | Site, Shopify |
| Skin irritation stat (Day) | **40%\* reduced skin irritation**, always with a footnote (see below) | SCINQ, Site |
| Neurophroline™ | **Night Cream only.** Day Cream actives: Neurobiox™, Mimiskin™, Hydagen® Aquaporin | Project |
| Cortisol claim | Use the website wording, **"reduces cortisol levels in the skin by 70%\*"**, and add the footnote. The figure comes from clinical testing of the ingredient (Neurophroline™), not of the finished cream. | SCINQ, Site |

### Footnote rule for the bot
Every statistic gets an asterisk plus one footnote line:
- Night Cream / Neurophroline™ stats (70% cortisol, 41% skin healing, 57% luminosity): `*Results based on clinical testing of Neurophroline™. Individual results may vary.`
- Day Cream stats (61% fine lines, 40% irritation, 38% pollutant adhesion): `*Based on clinical testing of the ingredients (Neurobiox™, Mimiskin™). Individual results may vary.`
- If asked whether the cream itself was clinically tested: **no product-level results yet.** Trials are planned and ongoing. Current figures come from ingredient studies.

### Approved stats (as on scinq.in)
| Product | Stats |
|---|---|
| Calm Essence Night Cream | 70%\* decreased cortisol · 41%\* increased skin healing · 24hr+ hydration |
| Dew Defence Day Cream | up to 61%\* fewer fine lines · 40%\* reduced skin irritation · up to 38%\* reduced pollutant adhesion · 24hr+ hydration |

---

## 2. Customer FAQs — final answers

### Shipping
- **India only. No international shipping.** [SCINQ]
- Orders are dispatched within **2–3 business days**, not counting Sundays and public holidays. Items in one order may ship separately.
- Delivery after dispatch: **3–5 business days** to metro cities, **5–7 business days** elsewhere.
- **Shipping is free** on all orders in India. [Shopify rate ₹0]
- The courier makes **3 delivery attempts**, and the customer can reschedule on WhatsApp. After the third failed attempt, the order goes back to the warehouse.
- If an order is marked delivered but hasn't arrived, the customer should report it within **48 hours**.
- Customers shouldn't accept open or tampered parcels.

### Payment
- **All online payment methods** are accepted at checkout on scinq.in. [SCINQ]
- **No cash on delivery (COD).** [SCINQ]
- If money was debited but no order was placed, it's usually reversed automatically within 7–14 business days.

### Order tracking
- A tracking link is sent on **WhatsApp and email** once the order ships.
- Customers can also track at **https://scinq.in/pages/track-my-order** by entering the **AWB number** from the tracking message.
- The order ID is in the confirmation email. If it hasn't arrived, check spam.

### Cancellations, returns and refunds
- **Cancel** within **3 hours of ordering or before dispatch**, whichever comes first, via WhatsApp or email with the order ID. Shipped orders can't be cancelled.
- To **change** an address, phone or email, the same window applies.
- **Returns** are accepted only for products that arrive **damaged, wrong or incomplete**. The customer must send an **unboxing video and photos within 24 hours** of delivery. The product must be unused and in its original packaging.
- **Not returnable:** opened, used or tampered products, and "didn't suit my skin". The bot can offer usage guidance instead.
- **Refunds** come as a **SCINQ e-voucher, valid for 6 months**, emailed within about 48 hours of pickup and quality check. Cancellation refunds also come as an e-voucher (allow at least 7 business days).

### Products, sizes, prices
| Product | Size | Price |
|---|---|---|
| Dew Defence Day Cream With Neurobiox™ | 50g / 20g | Rs. 3,000 / Rs. 2,000 |
| Calm Essence Night Cream With Neurophroline™ | 50g / 20g | Rs. 4,300 / Rs. 3,000 |
| Dawn to Dusk Skin Wellness Collection | Day 50g + Night 50g + steel spatula + thank-you letter, in a gift box | Rs. 6,800 |

- **Shelf life: 3 years.** [SCINQ]
- **Storage:** below 30 °C, away from heat and direct sunlight.
- **Caution:** for external use only. Keep away from eyes, open wounds, cuts and burns, and out of reach of children.

### Offers
- **Launch offer: buy a 50g cream and get the other cream in 20g free.** Buy Day 50g → get Night 20g free. Buy Night 50g → get Day 20g free. It runs until about **January–February 2027**. [SCINQ, Site]
- **FEST10:** the festive offer currently running. [SCINQ] ⚠️ Terms are needed before the bot can explain it (see section 3).
- The bot shouldn't make up or hand out any other code. For other offers, point customers to scinq.in.

### SPF
**The Day Cream has no SPF.** The bot says to use a separate sunscreen every morning after the Day Cream. [SCINQ]

### Pregnancy / breastfeeding
**No claim.** The bot says: "We don't currently make a pregnancy or breastfeeding claim. Please consult your doctor before use." [SCINQ]

### Who is it for?
- **Suitable for everyone:** all genders and all skin types, including oily, acne-prone and sensitive skin. **No minimum age.** [SCINQ, Site]
- A **patch test** is recommended before first use.
- (Internal only, not for the bot: the target consumer is women aged 25–45.)

### Vegan / fragrance
- **Vegan and cruelty-free.** No added sulphates or parabens. Dermatologically tested. Made in India.
- **No fragrance-free option.** Both creams use essential-oil fragrance: uplifting in the Day Cream, calming in the Night Cream.

### Where to buy
- **Only at www.scinq.in.** [SCINQ]
- **Not on Nykaa.** A **Tira** listing is planned but **not live yet**. [SCINQ]

### Contact
- Email **support@scinq.in** · Phone **+91 91091 09172** · WhatsApp
- Hours: **10 AM–6 PM IST, Monday–Friday** (not on holidays)

### Links
- Day Cream: https://scinq.in/products/dew-defence-day-cream-with-neurobiox
- Night Cream: https://scinq.in/products/calm-essence-night-cream-with-neurophroline
- Gift set: https://scinq.in/products/scinq-dawn-to-dusk-skin-wellness-collection
- Shipping & Returns: https://scinq.in/pages/shipping-and-returns
- Track order: https://scinq.in/pages/track-my-order
- Contact: https://scinq.in/pages/contact
- FAQ: on the homepage, https://scinq.in

---

## 3. Website and store fixes (the site disagrees with SCINQ's answers)
The bot follows SCINQ's answers above. Fixing these keeps customers from seeing two different answers.

1. **COD:** the Shipping & Returns page and the store FAQ still say COD is available on request (₹100 per product). Remove this, since there's no COD.
2. **Pregnancy:** the store FAQ says the products are "safe during pregnancy and breastfeeding". Remove it, since you make no claim.
3. **Sign-up 10% off:** the homepage header, the popup and both product pages still say "Sign up and get 10% off your first order". There's no matching 10% code in Shopify. Either set up the code or take the popup down.
4. **FEST10:** it isn't on the website, and it isn't an active discount in Shopify (the only active codes are NEW15 and GET100). Check that it works at checkout, and send its terms (discount %, end date, minimum order) so the bot can explain it.
5. **Footnotes:** the 70%, 41%, 61%, 40% and 38% stats on the product pages have no asterisk or source line. Add the footnotes from section 1.
6. **International shipping:** Shopify has an International zone at ₹1,700. Turn it off so overseas customers can't check out.
7. **Old email:** `support@scinqneurocosmetics.com` still appears in the Refund policy, the Terms and the Contact page's mailto link. Change it to support@scinq.in.
8. **Phone typo:** the last line of the Shipping policy says +91 9109109**127**. It should be …172.
9. **"Airless bottles … activated by pumping"** in the store FAQ: the creams come in jars, so remove this line.
10. **Shopify listings:** the gift box description still shows the placeholder "description", and the two "50g + free 20g" listings have their titles, prices and images swapped.

## 4. Still open (low priority)
- Period after opening: shelf life is 3 years unopened, but the "use within X months once opened" figure isn't known. Check the PAO symbol on the carton.
- Product-level clinical results: trials are ongoing. Update the bot when results come out.
- Tira: update "where to buy" when the listing goes live.
