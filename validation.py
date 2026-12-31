import uuid

# Batas harga sesuai kolom Numeric(12, 2)
MAX_PRICE = 9_999_999_999.99


def is_valid_uuid(value):
    try:
        uuid.UUID(str(value))
        return True
    except ValueError:
        return False


def validate_product_data(data, require_all=True):
    """
    Validasi field produk dari request body.

    Args:
        data: dict dari request body
        require_all: True untuk POST (name, price, category_id wajib ada),
                     False untuk PUT (hanya field yang dikirim yang dicek)

    Returns:
        (pesan_error, status_code) kalau gagal, atau (None, None) kalau lolos.
    """
    if require_all:
        required = ["name", "price", "category_id"]
        missing = [f for f in required if data.get(f) in (None, "")]
        if missing:
            return f"Missing required fields: {', '.join(missing)}", 400

    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not name.strip():
            return "name must be a non-empty string", 400
        if len(name.strip()) > 255:
            return "name cannot exceed 255 characters", 422

    if "description" in data:
        description = data["description"]
        if description is not None and not isinstance(description, str):
            return "description must be a string", 400

    if "price" in data:
        price = data["price"]
        if not isinstance(price, (int, float)) or isinstance(price, bool):
            return "price must be a number", 400
        if price < 0:
            return "price must be 0 or greater", 422
        if price > MAX_PRICE:
            return f"price cannot exceed {MAX_PRICE}", 422

    if "stock" in data:
        stock = data["stock"]
        if not isinstance(stock, int) or isinstance(stock, bool):
            return "stock must be an integer", 400
        if stock < 0:
            return "stock must be 0 or greater", 422

    if "category_id" in data and not is_valid_uuid(data["category_id"]):
        return "category_id must be a valid UUID", 400

    return None, None


def validate_category_data(data, require_all=True):
    """
    Validasi field kategori dari request body.

    Returns:
        (pesan_error, status_code) kalau gagal, atau (None, None) kalau lolos.
    """
    if require_all and data.get("name") in (None, ""):
        return "Missing required fields: name", 400

    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not name.strip():
            return "name must be a non-empty string", 400
        if len(name.strip()) > 100:
            return "name cannot exceed 100 characters", 422

    if "description" in data:
        description = data["description"]
        if description is not None and not isinstance(description, str):
            return "description must be a string", 400

    return None, None
