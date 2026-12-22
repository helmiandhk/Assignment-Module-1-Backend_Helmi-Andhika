DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders      CASCADE;
DROP TABLE IF EXISTS products    CASCADE;
DROP TABLE IF EXISTS categories  CASCADE;
DROP TABLE IF EXISTS users       CASCADE;

CREATE TABLE users (
	user_id    	UUID DEFAULT gen_random_uuid(),
    name 			VARCHAR(100) NOT NULL,
    email 			VARCHAR(255) NOT NULL,
    phone_number  	VARCHAR(20),
    created_at 		TIMESTAMPTZ NOT NULL DEFAULT now(),
	CONSTRAINT users_pk PRIMARY KEY (user_id),
	CONSTRAINT users_email_unique UNIQUE (email)
);

CREATE TABLE categories (
	category_id UUID DEFAULT gen_random_uuid(),
    name        VARCHAR(100) NOT NULL,
    description TEXT,
	CONSTRAINT categories_pk PRIMARY KEY (category_id),
	CONSTRAINT categories_name_unique UNIQUE (name)
);

CREATE TABLE products (
	product_id  UUID DEFAULT gen_random_uuid(),
    category_id UUID NOT NULL,
    name        VARCHAR(255) NOT NULL,
    description TEXT,
    price       NUMERIC(12, 2) NOT NULL CHECK (price >= 0),
    stock       INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
	CONSTRAINT products_pk PRIMARY KEY (product_id),
	CONSTRAINT products_category_fK FOREIGN KEY (category_id)
		REFERENCES categories (category_id) ON DELETE RESTRICT
);

CREATE TABLE orders (
    order_id		UUID DEFAULT gen_random_uuid(),
    user_id 	 	UUID NOT NULL,
    total_amount	NUMERIC(12,2) NOT NULL CHECK (total_amount >= 0),
    status			VARCHAR(20) NOT NULL DEFAULT 'pending'
                 	CHECK (status IN ('pending', 'paid', 'shipped', 'delivered', 'cancelled')), 
    ordered_at 		TIMESTAMPTZ NOT NULL DEFAULT now(),
	CONSTRAINT orders_pk PRIMARY KEY (order_id),
	CONSTRAINT orders_user_fk FOREIGN KEY (user_id)
		REFERENCES users(user_id) ON DELETE RESTRICT
);

CREATE TABLE order_items (
    order_item_id UUID DEFAULT gen_random_uuid(),
    order_id      UUID NOT NULL,
    product_id    UUID NOT NULL,
    quantity      INTEGER NOT NULL CHECK (quantity > 0),
    unit_price    NUMERIC(12, 2) NOT NULL CHECK (unit_price >= 0),
	CONSTRAINT order_items_pk PRIMARY KEY (order_item_id),
	CONSTRAINT order_items_order_product_unique UNIQUE (order_id, product_id),
	CONSTRAINT order_items_order_fk FOREIGN KEY (order_id)
		REFERENCES orders(order_id) ON DELETE CASCADE,
	CONSTRAINT order_items_product_fk FOREIGN KEY (product_id)
		REFERENCES products(product_id) ON DELETE RESTRICT
);
