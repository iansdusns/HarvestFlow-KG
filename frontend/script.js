
const API_URL = "https://harvest-flow-kg.vercel.app";
// Load data from backend
async function getData(endpoint) {
    const response = await fetch(`${API_URL}${endpoint}`);

    if (!response.ok) {
        throw new Error(`API error: ${endpoint}`);
    }

    return await response.json();
}

// Format numbers
function formatNumber(value) {
    return Number(value || 0).toLocaleString("en-US", {
        maximumFractionDigits: 2
    });
}

// Load dashboard
async function loadDashboard() {
    try {
        const [
            products,
            suppliers,
            orders,
            procurement,
            mlForecast
        ] = await Promise.all([
            getData("/api/products"),
            getData("/api/suppliers"),
            getData("/api/orders"),
            getData("/api/procurement"),
            getData("/api/ml-forecast")
        ]);

        renderOverview(products, suppliers, procurement);
        renderInventory(products);
        renderProcurement(procurement);
        renderSuppliers(suppliers);
        renderOrders(orders, products);
        renderForecast(mlForecast);

    } catch (error) {
        console.error("Dashboard loading error:", error);

        document.querySelector(".live-status").textContent = "● Connection error";
        document.querySelector(".live-status").style.color = "#c0392b";

        document.querySelectorAll(".loading").forEach(element => {
            element.textContent = "Could not load data. Check if backend is running.";
        });
    }
}

// Dashboard statistics
function renderOverview(products, suppliers, procurement) {
    const totalDemand = procurement.reduce(
        (sum, item) => sum + Number(item.forecast_next_7_days || 0), 0
    );

    const totalPurchase = procurement.reduce(
        (sum, item) => sum + Number(item.recommended_purchase || 0), 0
    );

    document.getElementById("total-products").textContent = products.length;
    document.getElementById("total-demand").textContent =
        `${formatNumber(totalDemand)} kg`;

    document.getElementById("total-purchase").textContent =
        `${formatNumber(totalPurchase)} kg`;

    document.getElementById("total-suppliers").textContent = suppliers.length;
}

// Inventory table
function renderInventory(products) {
    const body = document.getElementById("inventory-body");

    if (products.length === 0) {
        body.innerHTML = `<tr><td colspan="4">No products found.</td></tr>`;
        return;
    }

    body.innerHTML = products.map(product => `
        <tr>
            <td><strong>${product.name}</strong></td>
            <td>${product.unit}</td>
            <td>${formatNumber(product.price)} KGS</td>
            <td>${formatNumber(product.stock_quantity)} ${product.unit}</td>
        </tr>
    `).join("");
}

// Procurement recommendations
function renderProcurement(items) {
    const body = document.getElementById("procurement-body");

    if (items.length === 0) {
        body.innerHTML = `<tr><td colspan="4">No recommendations available.</td></tr>`;
        return;
    }

    body.innerHTML = items.map(item => `
        <tr>
            <td><strong>${item.product_name}</strong></td>
            <td>${formatNumber(item.forecast_next_7_days)} ${item.unit}</td>
            <td>${formatNumber(item.current_stock)} ${item.unit}</td>
            <td>
                <strong style="color:#23865b">
                    ${formatNumber(item.recommended_purchase)} ${item.unit}
                </strong>
            </td>
        </tr>
    `).join("");
}

// Suppliers
function renderSuppliers(suppliers) {
    const container = document.getElementById("suppliers-list");

    if (suppliers.length === 0) {
        container.innerHTML = `<p>No suppliers found.</p>`;
        return;
    }

    container.innerHTML = suppliers.map(supplier => `
        <div class="supplier-card">
            <h3>🌱 ${supplier.name}</h3>
            <p>📍 ${supplier.address || "Address not provided"}</p>
            <p>☎ ${supplier.phone || "Phone not provided"}</p>
        </div>
    `).join("");
}

// Orders

// Orders
function renderOrders(orders, products) {
    const body = document.getElementById("orders-body");

    if (orders.length === 0) {
        body.innerHTML = `<tr><td colspan="5">No orders found.</td></tr>`;
        return;
    }

    body.innerHTML = orders.map(order => {
        const product = products.find(
            item => item.id === order.product_id
        );

        const isReceived = order.status === "received";

        return `
            <tr>
                <td>#${order.id}</td>
                <td>${product ? product.name : "Product #" + order.product_id}</td>
                <td>${formatNumber(order.quantity)}</td>
                <td>
                    <span class="live-status">${order.status}</span>
                </td>
                <td>
                    ${isReceived
                ? '<span style="color:#23865b;">✓ Received</span>'
                : `<button
                                class="receive-order-btn"
                                onclick="receiveOrder(${order.id})"
                            >
                                Mark as Received
                            </button>`
            }
                </td>
            </tr>
        `;
    }).join("");
}

// Receive an order
async function receiveOrder(orderId) {
    const confirmed = confirm(
        `Are you sure you received order #${orderId}?`
    );

    if (!confirmed) {
        return;
    }

    try {
        const response = await fetch(
            `${API_URL}/api/orders/${orderId}/receive`,
            {
                method: "POST"
            }
        );

        const result = await response.json();

        if (!response.ok || result.error) {
            throw new Error(result.error || "Could not receive order.");
        }

        alert(
            `Order #${orderId} received successfully!\n` +
            `${result.product}: +${result.added_quantity} kg\n` +
            `New stock: ${result.new_stock} kg`
        );

        await loadDashboard();

    } catch (error) {
        alert("Error: " + error.message);
        console.error("Receive order error:", error);
    }
}

// AI forecast chart

// AI forecast charts for all products
function renderForecast(data) {
    const container = document.getElementById("forecast-chart");
    const methodContainer = document.getElementById("forecast-method");

    if (!data.forecasts || data.forecasts.length === 0) {
        container.innerHTML = `<p class="loading">No forecast data available.</p>`;
        methodContainer.textContent = "";
        return;
    }

    const forecastCards = data.forecasts.map(product => {
        const forecast = product.forecast || [];

        if (forecast.length === 0) {
            return `
                <div class="forecast-product">
                    <h3>${product.product}</h3>
                    <p>No forecast data available.</p>
                </div>
            `;
        }

        const maxValue = Math.max(
            ...forecast.map(day => Number(day.predicted_demand)),
            1
        );

        const bars = forecast.map(day => {
            const value = Number(day.predicted_demand);
            const height = Math.max((value / maxValue) * 100, 4);

            const date = new Date(day.date + "T00:00:00");

            const label = date.toLocaleDateString("en-US", {
                weekday: "short"
            });

            return `
                <div class="forecast-bar-item">
                    <strong>${formatNumber(value)}</strong>
                    <div
                        class="forecast-bar"
                        style="height:${height}%"
                        title="${formatNumber(value)} kg"
                    ></div>
                    <span>${label}</span>
                </div>
            `;
        }).join("");

        return `
            <div class="forecast-product" style="margin-bottom:30px;">
                <h3 style="margin-bottom:15px;">
                    ${product.product} · Daily predicted demand
                </h3>

                <div class="forecast-bars">
                    ${bars}
                </div>
            </div>
        `;
    }).join("");

    container.innerHTML = forecastCards;

    const methodDescriptions = data.forecasts.map(product => {
        let methodText = "";

        if (product.method === "average_fallback") {
            methodText = "Average fallback";
        } else if (product.method === "random_forest") {
            methodText = "Random Forest";
        } else {
            methodText = product.method || "Not specified";
        }

        return `${product.product}: ${methodText}; historical records: ${product.history_records ?? "unknown"}.`;
    });

    methodContainer.textContent = methodDescriptions.join(" ");
}


// Start dashboard
loadDashboard();

// Load products and suppliers into the order form
async function loadOrderOptions() {
    try {
        const [products, suppliers] = await Promise.all([
            getData("/api/products"),
            getData("/api/suppliers")
        ]);

        const productSelect = document.getElementById("order-product");
        const supplierSelect = document.getElementById("order-supplier");

        productSelect.innerHTML = '<option value="">Choose a product</option>';
        supplierSelect.innerHTML = '<option value="">Choose a supplier</option>';

        products.forEach(product => {
            const option = document.createElement("option");
            option.value = product.id;
            option.textContent = product.name;
            productSelect.appendChild(option);
        });

        suppliers.forEach(supplier => {
            const option = document.createElement("option");
            option.value = supplier.id;
            option.textContent = supplier.name;
            supplierSelect.appendChild(option);
        });

    } catch (error) {
        console.error("Could not load order options:", error);
    }
}

// Create a new order
document.getElementById("order-form").addEventListener("submit", async function (event) {
    event.preventDefault();

    const productId = Number(document.getElementById("order-product").value);
    const supplierId = Number(document.getElementById("order-supplier").value);
    const quantity = Number(document.getElementById("order-quantity").value);

    const message = document.getElementById("order-message");
    const button = event.currentTarget.querySelector(".create-order-btn");
    if (!productId || !supplierId || !quantity || quantity <= 0) {
        message.textContent = "Please fill in all fields correctly.";
        message.style.color = "#c0392b";
        return;
    }

    button.disabled = true;
    button.textContent = "Creating order...";
    message.textContent = "";

    try {
        const response = await fetch(`${API_URL}/api/orders`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                supplier_id: supplierId,
                product_id: productId,
                quantity: quantity
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(JSON.stringify(result.detail || result));
        }

        message.textContent = `Order #${result.id} created successfully!`;
        message.style.color = "#23865b";

        document.getElementById("order-form").reset();

        // Refresh the dashboard and recent orders
        await loadDashboard();

    } catch (error) {
        console.error("Order creation error:", error);

        message.textContent = "Could not create order: " + error.message;
        message.style.color = "#c0392b";

    } finally {
        button.disabled = false;
        button.textContent = "Create Order";
    }
});

// Initialize order form
loadOrderOptions();
// Register a new supplier
const supplierForm = document.getElementById("supplier-form");

if (supplierForm) {
    supplierForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const name = document.getElementById("supplier-name").value.trim();
        const phone = document.getElementById("supplier-phone").value.trim();
        const address = document.getElementById("supplier-address").value.trim();

        const message = document.getElementById("supplier-message");
        const button = supplierForm.querySelector("button[type='submit']");

        button.disabled = true;
        button.textContent = "Registering...";

        try {
            const response = await fetch(`${API_URL}/api/suppliers`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    name: name,
                    phone: phone,
                    address: address
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(JSON.stringify(result.detail || result));
            }

            message.textContent = `Supplier "${result.name}" registered successfully!`;
            message.style.color = "#23865b";

            supplierForm.reset();

            await loadDashboard();
            await loadOrderOptions();

        } catch (error) {
            message.textContent = "Error: " + error.message;
            message.style.color = "red";

        } finally {
            button.disabled = false;
            button.textContent = "Register Supplier";
        }
    });
}

// Capito menu
let menuItems = [];

// Load menu from backend
async function loadMenu() {
    try {
        menuItems = await getData("/api/menu");

        renderMenu(menuItems);
        loadMenuCategories();

    } catch (error) {
        console.error("Menu loading error:", error);

        document.getElementById("menu-list").innerHTML =
            "<p>Could not load menu. Please try again later.</p>";

        document.getElementById("menu-count").textContent =
            "Menu loading error";
    }
}

// Display menu items
function renderMenu(items) {
    const container = document.getElementById("menu-list");
    const count = document.getElementById("menu-count");

    count.textContent = `${items.length} menu items found`;

    if (items.length === 0) {
        container.innerHTML = "<p>No menu items found.</p>";
        return;
    }

    container.innerHTML = items.map(item => `
        <div class="supplier-card">
            <h3>${item.name}</h3>
            <p>${item.category || "Other"}</p>
            <p>${item.description || "No description available."}</p>
            <p>
                Weight:
                ${item.portion_weight_g !== null &&
            item.portion_weight_g !== undefined
            ? `${item.portion_weight_g} g`
            : "Not specified"
        }
            </p>
            <h3>${formatNumber(item.price)} KGS</h3>
        </div>
    `).join("");
}

// Load menu categories
function loadMenuCategories() {
    const categorySelect = document.getElementById("menu-category");

    const categories = [...new Set(
        menuItems.map(item => item.category).filter(Boolean)
    )].sort();

    categorySelect.innerHTML =
        '<option value="">All categories</option>';

    categories.forEach(category => {
        const option = document.createElement("option");
        option.value = category;
        option.textContent = category;
        categorySelect.appendChild(option);
    });
}

// Search and filter menu
function filterMenu() {
    const search = document.getElementById("menu-search")
        .value.toLowerCase();

    const category = document.getElementById("menu-category").value;

    const filteredItems = menuItems.filter(item => {
        const matchesName = item.name.toLowerCase().includes(search);
        const matchesCategory = !category || item.category === category;

        return matchesName && matchesCategory;
    });

    renderMenu(filteredItems);
}

// Menu search event
document.getElementById("menu-search").addEventListener("input", filterMenu);

document.getElementById("menu-category").addEventListener("change", filterMenu);

// Start loading menu
loadMenu();
