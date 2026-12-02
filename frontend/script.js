
// Render Backend URL
const API_URL = "http://127.0.0.1:5000";
// Load cart data from Flask backend
async function loadCart() {
    try {
        const response = await fetch(`${API_URL}/api/cart`);

        if (!response.ok) {
            throw new Error("Unable to load cart");
        }

        const data = await response.json();

        displayProducts(data.cart_items);
        displayAnalysis(data);
        
    } catch (error) {
        console.error("Error:", error);

        document.getElementById("product-list").innerHTML =
            "<p>Unable to connect to server. Please try again.</p>";
    }
}

// Display Products
function displayProducts(items) {
    const productList = document.getElementById("product-list");

    document.getElementById("cart-count").textContent =
        `You have ${items.reduce((total, item) => total + item.quantity, 0)} items in your cart`;

    if (!items.length) {
        productList.innerHTML =
            '<p class="empty">Your cart is empty. Add a product!</p>';
        return;
    }

    productList.innerHTML = items.map(item => `
        <div class="product-card">

            ${item.image
                ? `<img src="${escapeHTML(item.image)}" alt="${escapeHTML(item.name)}">`
                : '<div class="product-placeholder">🛍️</div>'
            }

            <div class="product-info">
                <h3>${escapeHTML(item.name)}</h3>
                <p>${escapeHTML(item.description || "")}</p>
                <p class="unit-price">
                    Price: ₹${Number(item.price).toFixed(2)}
                </p>
            </div>

            <div class="quantity">
                <a href="#" onclick="changeQuantity(${item.id}, 'decrease'); return false;">−</a>
                <span>${item.quantity}</span>
                <a href="#" onclick="changeQuantity(${item.id}, 'increase'); return false;">+</a>
            </div>

            <div class="price">
                ₹${(item.price * item.quantity).toFixed(2)}
            </div>

            <a class="delete" href="#"
                onclick="removeProduct(${item.id}); return false;">🗑</a>

        </div>
    `).join("");
}

// Display Python Analysis
function displayAnalysis(data) {
    document.getElementById("min-price").textContent = `₹${data.min_price}`;
    document.getElementById("max-price").textContent = `₹${data.max_price}`;
    document.getElementById("product-count").textContent = data.product_count;
    document.getElementById("cart-quantity").textContent = data.cart_count;
    document.getElementById("price-count").textContent = data.price_count;
    document.getElementById("first-index").textContent = data.first_index;
    document.getElementById("total-price").textContent = `₹${data.total_price}`;
    document.getElementById("price-tuple").textContent = data.price_tuple;
    document.getElementById("tuple-length").textContent = data.tuple_length;
    document.getElementById("target-price").textContent = `₹${data.target_price}`;

    document.getElementById("subtotal").textContent = `₹${data.subtotal}`;
    document.getElementById("shipping").textContent = `₹${data.shipping}`;
    document.getElementById("grand-total").textContent = `₹${data.grand_total}`;
}

// Add New Product
document.getElementById("add-product-form").addEventListener("submit", async function(event) {
    event.preventDefault();

    const formData = new FormData(this);

    const product = Object.fromEntries(formData.entries());

    product.price = Number(product.price);
    product.quantity = Number(product.quantity);

    try {
        const response = await fetch(`${API_URL}/api/add_product`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(product)
        });

        const result = await response.json();

        if (!response.ok) throw new Error(result.error || "Add failed");

        this.reset();
        this.elements.quantity.value = 1;
        loadCart();

    } catch (error) {
        alert(error.message);
    }
});

// Increase or Decrease Quantity
async function changeQuantity(id, action) {
    try {
        const response = await fetch(`${API_URL}/api/${action}/${id}`, {
            method: "POST"
        });

        if (!response.ok) throw new Error("Quantity update failed");

        loadCart();

    } catch (error) {
        alert(error.message);
    }
}

// Remove Product
async function removeProduct(id) {
    if (!confirm("Are you sure you want to remove this product?")) return;

    try {
        const response = await fetch(`${API_URL}/api/remove/${id}`, {
            method: "DELETE"
        });

        if (!response.ok) throw new Error("Remove failed");

        loadCart();

    } catch (error) {
        alert(error.message);
    }
}

// Checkout
document.getElementById("checkout-form").addEventListener("submit", async function(event) {
    event.preventDefault();

    const customerName = document.getElementById("customer-name").value;

    try {
        const response = await fetch(`${API_URL}/api/checkout`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ name: customerName })
        });

        const result = await response.json();

        if (!response.ok) throw new Error(result.error || "Checkout failed");

        alert(result.message || "Checkout successful!");

        loadCart();

    } catch (error) {
        alert(error.message);
    }
});

// Escape HTML to safely display text
function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

// Load cart when page opens
loadCart();
