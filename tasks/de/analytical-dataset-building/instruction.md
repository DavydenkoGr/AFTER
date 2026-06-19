# Building an Analytical Dataset with DuckDB

You are given 4 CSV files with online store data:

- `environment/data/users.csv` — users (user_id, name, city, registered_at)
- `environment/data/orders.csv` — orders (order_id, user_id, product_id, amount, discount, status, created_at)
- `environment/data/products.csv` — products (product_id, product_name, category, price)
- `environment/data/reviews.csv` — reviews (review_id, order_id, rating, text)

Using DuckDB, build an analytical dataset:

1. Join the tables: `users` LEFT JOIN `orders` ON `user_id`, JOIN `products` ON `product_id`, LEFT JOIN `reviews` ON `order_id`.
2. Keep only orders with status `completed`.
3. Add a computed column `total_with_discount = amount * (1 - discount / 100)`.
4. Cast the `created_at` column to DATE type.
5. Save the result:
   - `analytics.csv` — all columns of the final dataset
   - `summary.json` — an object with the following keys:
     - `n_rows` — number of rows
     - `n_users` — number of unique users
     - `total_revenue` — sum of `total_with_discount` (rounded to 2 decimal places)
     - `avg_rating` — average rating from reviews (rounded to 2 decimal places; only consider rows that have a review)
