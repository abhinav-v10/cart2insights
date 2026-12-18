# Business Insights and Recommendations

Every finding follows **Observation -> Interpretation -> Business Impact**.
Numbers come from the SQL analysis (notebook 04), EDA (06) and statistical tests (07). Revenue = item price + freight of delivered orders.
Period: Sept 2016 - Oct 2018 (almost all activity is from Jan 2017 to Aug 2018).

## 1. Late delivery is the biggest driver of unhappy customers
- **Observation:** delayed orders (8.1% of delivered orders) average a review score of **2.56** vs **4.29** for on-time orders. The t-test confirms the
  1.73-point gap (p < 0.001, Cohen's d = -1.21, a very large effect). 53% of delayed orders get a 1 or 2 star review, against 9% of on-time orders.
  Delayed orders make up about **34% of all 1-2 star reviews** although they are only 8% of orders.
- **Interpretation:** customers judge the whole experience by whether the package arrives when promised; product quality is not the main
  cause of bad ratings. The score falls steadily as delivery time rises (4.4 for 0-7 days, about 2.3 after 30 days).
- **Business impact:** fixing delays is the fastest way to raise average rating, reduce complaints and protect repeat business.

## 2. Delivery performance depends heavily on location
- **Observation:** São Paulo orders arrive in about 7 days (median) with 94% on time. Pará, Maranhão and Ceará take 18-21 days.
  Maranhão has only 80% on-time deliveries (19.7% late), Ceará 85%, Bahia 86%, Rio de Janeiro 86.5%.
- **Interpretation:** sellers and carriers are concentrated around São Paulo, so distance and logistics, not individual orders, drive delay.
  The estimated delivery date is also less reliable in the north-east.
- **Business impact:** slow regions have lower review scores (e.g. Maranhão about 3.8 vs 4.25 in SP) and are harder to grow.

## 3. Sales grew strongly and Black Friday is the peak
- **Observation:** monthly revenue grew almost every month of 2017; November 2017 (Black Friday) reached about R$1.15M (+54% vs October) and
  then stayed at about 6,000-7,000 delivered orders a month through 2018.
- **Interpretation:** the platform grew rapidly and the growth was lasting; the seasonal event brought a one-off spike on top of it.
- **Business impact:** inventory, seller capacity and carrier capacity must be planned for November; the spike also raises delay risk (see finding 1).

## 4. Business is geographically concentrated
- **Observation:** São Paulo has about 42% of delivered orders and ~R$5.8M revenue; SP, RJ and MG together generate most of the revenue.
  27 states are served but 12 states have more than 1,000 customers.
- **Interpretation:** the platform is a south-east Brazil business; other regions are still small.
- **Business impact:** growth potential exists elsewhere but requires better logistics (finding 2). Dependence on one region is also a risk.

## 5. Repeat purchasing is very low
- **Observation:** only **3.1%** of customers (2,997 of 96,096) ordered more than once, and they account for only 5.8% of total spending.
- **Interpretation:** the platform behaves like a marketplace where customers arrive via search for a single purchase; there is little loyalty.
  Repeat customers do not spend more per order (about R$149 vs R$160).
- **Business impact:** almost all revenue must be won again with new-customer acquisition. Even a small increase in the repeat rate would be
  a cheap source of growth.

## 6. Category mix: a few categories dominate and spending differs by category
- **Observation:** the top 10 categories hold about **62%** of revenue (health_beauty 9.2%, watches_gifts 8.2%, bed_bath_table 7.9%).
  ANOVA shows order value differs significantly across categories (p < 0.001), although category explains only ~10% of the variation.
  Highest median order value: office furniture (R$207), watches & gifts (R$159); lowest: electronics (R$38) and telephony (R$45).
- **Interpretation:** high-volume categories are not always high-value: bed_bath_table sells the most items, watches_gifts earns more per order.
- **Business impact:** category strategy should differ: volume and bundling for cheap items, trust and financing for high-ticket items.

## 7. Seller revenue is highly concentrated
- **Observation:** the top 10% of sellers generate about **67%** of item revenue and the top 20% about 83%. The top 10 sellers alone hold about 13%.
  Among 634 sellers with 30+ orders, 189 average below 4.0 stars and 25 below 3.5.
- **Interpretation:** a small group of professional sellers carries the marketplace; a long tail sells little.
- **Business impact:** losing a few top sellers would hurt revenue; weak, high-volume sellers hurt the platform's reputation.

## 8. Some categories disappoint customers
- **Observation:** among categories with enough reviews, `office_furniture` has the lowest average score (3.49), followed by `fixed_telephony` (3.68)
  and `audio`/`home_confort` (3.83). Products with no category (`unknown`) average 3.84.
- **Interpretation:** bulky items such as furniture suffer more from damage and late deliveries; unknown-category products have poor listing data.
- **Business impact:** these categories are the best places to improve packaging, delivery promises and product information.

## 9. Credit card and instalments dominate payments
- **Observation:** credit card carries 78% of the money (average 3.5 instalments, up to 24); boleto about 18%. Large purchases (over R$1,000) are
  often paid in 10 instalments. The chi-square test shows payment method and order status are associated but the effect is negligible (Cramer's V = 0.03);
  the one noticeable difference is that **voucher** orders are cancelled more often (2.8% vs about 0.5%).
- **Interpretation:** instalments make expensive items affordable; payment method is not a major driver of order success except for vouchers.
- **Business impact:** keep instalment offers for high-ticket items and review the voucher cancellation process.

## 10. Order values are skewed - averages mislead
- **Observation:** the average order value is R$160 but the median is R$105; a few orders are worth over R$10,000. Freight is about 14% of revenue
  and is a much larger share of the price for cheap items.
- **Interpretation:** most customers buy one cheap item (89% of orders have a single item).
- **Business impact:** reports should show medians next to averages; free-shipping thresholds or basket-building offers could raise order value.

---

# Recommendations (actionable)

| # | Recommendation | Based on finding | Expected effect |
|---|---|---|---|
| 1 | Make the estimated delivery date more realistic for slow regions (north-east) and send proactive "your order is late" messages with compensation | 1, 2 | fewer 1-2 star reviews, higher average rating |
| 2 | Set up carrier / seller service levels and monitor on-time rate by state on the dashboard (Delivery page) | 1, 2 | fewer delays |
| 3 | Add regional fulfilment partners or warehouses outside São Paulo for MA, CE, BA, PA | 2, 4 | shorter delivery times, regional growth |
| 4 | Prepare for Black Friday: extra carrier capacity, seller stock checks, early delivery cut-off messaging | 3, 1 | keep the peak month on time |
| 5 | Launch a loyalty / re-engagement programme (coupon after the first delivered order, review-based follow-up) | 5 | raise the 3% repeat rate |
| 6 | Support the top sellers and put low-rated high-volume sellers on an improvement plan | 7, 8 | protect revenue and reputation |
| 7 | Improve packaging and delivery promises for office furniture and similar bulky items; improve listing data for products with no category | 8 | higher ratings in the weakest categories |
| 8 | Keep and promote instalments for high-ticket items; audit the voucher / cancellation process | 9 | higher conversion on expensive items, fewer cancellations |
| 9 | Introduce basket-building offers (bundles, free shipping above a threshold) for the 89% single-item orders | 10 | higher average order value |

## Limitations
- Data covers only 2016-2018 and one marketplace; results may not hold today.
- Review scores are only available for customers who answered the survey.
- Statistical tests show association and strong evidence, but a delivery delay is not the only possible cause of low ratings (causality is not proven).
- Revenue uses item price + freight; payment value (which also contains instalment interest and vouchers) is not used for revenue.
