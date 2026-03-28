const apiBase = "/api";
const statuses = [
  "pending",
  "validated",
  "sourcing",
  "packed",
  "out_for_delivery",
  "delivered",
  "exception",
];

const statusGrid = document.getElementById("statusGrid");
const ordersTable = document.getElementById("ordersTable");
const exportsView = document.getElementById("exportsView");
const exportsPreview = document.getElementById("exportsPreview");
const statusFilter = document.getElementById("statusFilter");
const activityBanner = document.getElementById("activityBanner");
const orderPayload = document.getElementById("orderPayload");
const rulePayload = document.getElementById("rulePayload");
const createResult = document.getElementById("createResult");
const ruleTestResult = document.getElementById("ruleTestResult");
const rulesList = document.getElementById("rulesList");
const ruleSelect = document.getElementById("ruleSelect");
const selectedOrderEmpty = document.getElementById("selectedOrderEmpty");
const selectedOrderView = document.getElementById("selectedOrderView");
const orderSummary = document.getElementById("orderSummary");
const validationResult = document.getElementById("validationResult");
const statusHistory = document.getElementById("statusHistory");
const nextStatus = document.getElementById("nextStatus");
const statusNotes = document.getElementById("statusNotes");
const updateStatusButton = document.getElementById("updateStatusButton");
const autoRefresh = document.getElementById("autoRefresh");

const state = {
  orders: [],
  rules: [],
  exports: null,
  selectedOrderId: null,
  autoRefreshTimer: null,
};

async function request(path, options = {}) {
  const response = await fetch(`${apiBase}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const error = await response.text();
    throw new Error(error || `Request failed: ${response.status}`);
  }
  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    return response.json();
  }
  return response.text();
}

function titleize(status) {
  return status.replaceAll("_", " ");
}

function prettyJson(value) {
  return JSON.stringify(value, null, 2);
}

function showMessage(target, message, tone = "info") {
  target.textContent = message;
  target.className = `callout ${tone}`;
}

function transitionOptions(currentStatus) {
  const map = {
    pending: ["validated", "exception"],
    validated: ["sourcing", "exception"],
    sourcing: ["packed", "exception"],
    packed: ["out_for_delivery", "exception"],
    out_for_delivery: ["delivered", "exception"],
    delivered: [],
    exception: ["pending", "validated"],
  };
  return map[currentStatus] || [];
}

function renderStatusGrid(orders) {
  const counts = Object.fromEntries(statuses.map((status) => [status, 0]));
  orders.forEach((order) => {
    counts[order.status] = (counts[order.status] || 0) + 1;
  });

  statusGrid.innerHTML = statuses
    .map(
      (status) => `
        <button class="status-card" data-filter="${status}">
          <span class="status-value">${counts[status] || 0}</span>
          <span class="status-label">${titleize(status)}</span>
        </button>
      `,
    )
    .join("");

  statusGrid.querySelectorAll(".status-card").forEach((button) => {
    button.addEventListener("click", () => {
      statusFilter.value = button.dataset.filter;
      loadOrders();
    });
  });

  activityBanner.innerHTML = `
    <strong>${orders.length}</strong> orders in the system.
    <strong>${counts.exception || 0}</strong> currently need exception handling.
  `;
}

function renderOrders(orders) {
  if (!orders.length) {
    ordersTable.innerHTML = '<p class="empty">No orders match the current filter.</p>';
    return;
  }

  const rows = orders
    .map(
      (order) => `
        <tr class="clickable-row" data-order-id="${order.order_id}">
          <td>${order.order_id}</td>
          <td>${order.customer.name}</td>
          <td>${order.items.length}</td>
          <td><span class="pill pill-${order.status}">${titleize(order.status)}</span></td>
          <td>${order.delivery_window.date} ${order.delivery_window.time_start}-${order.delivery_window.time_end}</td>
        </tr>
      `,
    )
    .join("");

  ordersTable.innerHTML = `
    <table class="data-table">
      <thead>
        <tr>
          <th>Order</th>
          <th>Customer</th>
          <th>Items</th>
          <th>Status</th>
          <th>Delivery window</th>
        </tr>
      </thead>
      <tbody>${rows}</tbody>
    </table>
  `;

  ordersTable.querySelectorAll(".clickable-row").forEach((row) => {
    row.addEventListener("click", () => selectOrder(row.dataset.orderId));
  });
}

function renderRules(rules) {
  if (!rules.length) {
    rulesList.innerHTML = '<p class="empty">No rules loaded yet. Seed the default ruleset.</p>';
    ruleSelect.innerHTML = '<option value="">No rules available</option>';
    return;
  }

  rulesList.innerHTML = rules
    .map(
      (rule) => `
        <article class="list-card">
          <div class="list-card-top">
            <strong>${rule.name}</strong>
            <span class="pill">${rule.rule_type}</span>
          </div>
          <p class="hint">${rule.description || "No description"}</p>
          <p class="micro">Priority ${rule.priority} • ${rule.active ? "Active" : "Inactive"}</p>
        </article>
      `,
    )
    .join("");

  ruleSelect.innerHTML = rules
    .map((rule) => `<option value="${rule.rule_id}">${rule.name}</option>`)
    .join("");
}

function renderSelectedOrder(order) {
  if (!order) {
    selectedOrderEmpty.classList.remove("hidden");
    selectedOrderView.classList.add("hidden");
    return;
  }

  selectedOrderEmpty.classList.add("hidden");
  selectedOrderView.classList.remove("hidden");
  orderSummary.innerHTML = `
    <article class="list-card">
      <div class="list-card-top">
        <strong>${order.order_id}</strong>
        <span class="pill pill-${order.status}">${titleize(order.status)}</span>
      </div>
      <p class="micro">${order.customer.name} • ${order.customer.customer_id}</p>
      <p class="micro">${order.customer.delivery_address.street}, ${order.customer.delivery_address.city}</p>
      <p class="micro">Delivery ${order.delivery_window.date} ${order.delivery_window.time_start}-${order.delivery_window.time_end}</p>
      <p class="micro">Items: ${order.items.map((item) => `${item.name} (${item.quantity} ${item.unit})`).join(", ")}</p>
    </article>
  `;
  validationResult.textContent = prettyJson(order.validation_result || { status: "n/a", issues: [] });
  statusHistory.innerHTML = (order.status_history || [])
    .map(
      (event) => `
        <article class="list-card">
          <div class="list-card-top">
            <strong>${titleize(event.status)}</strong>
            <span class="micro">${new Date(event.timestamp).toLocaleString()}</span>
          </div>
          <p class="micro">Updated by ${event.updated_by}</p>
          <p class="hint">${event.notes || "No note"}</p>
        </article>
      `,
    )
    .join("");

  const available = transitionOptions(order.status);
  nextStatus.innerHTML = available.length
    ? available.map((status) => `<option value="${status}">${titleize(status)}</option>`).join("")
    : '<option value="">No transitions available</option>';
  updateStatusButton.disabled = available.length === 0;
}

function renderExports(data) {
  const vendorFeeds = data.vendor_feeds || [];
  const picklists = data.picklists || [];
  const manifests = data.manifests || [];

  exportsView.innerHTML = `
    <article class="export-card">
      <h3>Vendor feeds</h3>
      <p>${vendorFeeds.length} feed(s) ready</p>
      <div class="link-row">
        <a href="/api/exports/vendor-feeds?format=json" target="_blank" rel="noreferrer">View JSON</a>
        <a href="/api/exports/vendor-feeds?format=csv" target="_blank" rel="noreferrer">Download CSV</a>
      </div>
    </article>
    <article class="export-card">
      <h3>Pick lists</h3>
      <p>${picklists.length} pick list(s) ready</p>
      <div class="link-row">
        <a href="/api/exports/picklists?format=json" target="_blank" rel="noreferrer">View JSON</a>
        <a href="/api/exports/picklists?format=csv" target="_blank" rel="noreferrer">Download CSV</a>
      </div>
    </article>
    <article class="export-card">
      <h3>Manifests</h3>
      <p>${manifests.length} manifest(s) ready</p>
      <div class="link-row">
        <a href="/api/exports/manifests?format=json" target="_blank" rel="noreferrer">View JSON</a>
        <a href="/api/exports/manifests?format=csv" target="_blank" rel="noreferrer">Download CSV</a>
      </div>
    </article>
  `;

  exportsPreview.textContent = prettyJson(data);
}

async function loadOrders() {
  const query = statusFilter.value ? `?status=${statusFilter.value}` : "";
  const data = await request(`/orders${query}`);
  renderOrders(data.orders);
}

async function selectOrder(orderId) {
  state.selectedOrderId = orderId;
  const order = await request(`/orders/${orderId}`);
  renderSelectedOrder(order);
}

async function loadExamplePayloads() {
  const example = await request("/mock/example");
  orderPayload.value = prettyJson(example);
  rulePayload.value = prettyJson(example);
}

async function refresh() {
  const [orders, exports, rules] = await Promise.all([
    request("/orders"),
    request("/exports"),
    request("/rules"),
  ]);
  state.orders = orders.orders;
  state.exports = exports;
  state.rules = rules.rules || [];

  renderStatusGrid(state.orders);
  await loadOrders();
  renderRules(state.rules);
  renderExports(state.exports);

  if (state.selectedOrderId) {
    try {
      await selectOrder(state.selectedOrderId);
    } catch (_error) {
      state.selectedOrderId = null;
      renderSelectedOrder(null);
    }
  }
}

document.getElementById("generateButton").addEventListener("click", async () => {
  await request("/mock/generate?count=5", { method: "POST" });
  await refresh();
});

document.getElementById("seedRulesButton").addEventListener("click", async () => {
  await request("/rules/seed", { method: "POST" });
  await refresh();
});

document.getElementById("resetButton").addEventListener("click", async () => {
  await request("/mock/reset", { method: "POST" });
  state.selectedOrderId = null;
  renderSelectedOrder(null);
  showMessage(createResult, "Demo data reset.", "success");
  await refresh();
});

document.getElementById("refreshButton").addEventListener("click", refresh);
document.getElementById("loadExampleButton").addEventListener("click", loadExamplePayloads);
statusFilter.addEventListener("change", loadOrders);

document.getElementById("submitOrderButton").addEventListener("click", async () => {
  try {
    const payload = JSON.parse(orderPayload.value);
    const result = await request("/orders", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    showMessage(createResult, `Created ${result.order_id} with status ${result.status}.`, "success");
    await refresh();
  } catch (error) {
    showMessage(createResult, `Order submit failed: ${error.message}`, "error");
  }
});

document.getElementById("testRuleButton").addEventListener("click", async () => {
  try {
    if (!ruleSelect.value) {
      throw new Error("Seed or create a rule first.");
    }
    const payload = JSON.parse(rulePayload.value);
    const result = await request(`/rules/${ruleSelect.value}/test`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
    ruleTestResult.textContent = `Rule test returned ${result.status}.\n\n${prettyJson(result)}`;
    ruleTestResult.className = "callout success";
  } catch (error) {
    showMessage(ruleTestResult, `Rule test failed: ${error.message}`, "error");
  }
});

document.getElementById("updateStatusButton").addEventListener("click", async () => {
  try {
    if (!state.selectedOrderId || !nextStatus.value) {
      throw new Error("Select an order and a valid transition first.");
    }
    await request(`/orders/${state.selectedOrderId}/status`, {
      method: "PUT",
      body: JSON.stringify({
        status: nextStatus.value,
        updated_by: "dashboard_user",
        notes: statusNotes.value || null,
      }),
    });
    statusNotes.value = "";
    await refresh();
  } catch (error) {
    showMessage(createResult, `Status update failed: ${error.message}`, "error");
  }
});

autoRefresh.addEventListener("change", (event) => {
  if (event.target.checked) {
    state.autoRefreshTimer = setInterval(refresh, 5000);
  } else if (state.autoRefreshTimer) {
    clearInterval(state.autoRefreshTimer);
    state.autoRefreshTimer = null;
  }
});

Promise.all([loadExamplePayloads(), refresh()]).catch((error) => {
  ordersTable.innerHTML = `<p class="empty">Failed to load dashboard data: ${error.message}</p>`;
});

state.autoRefreshTimer = setInterval(refresh, 5000);
