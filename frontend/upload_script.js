const API_BASE = "http://127.0.0.1:8000";
const form = document.getElementById("uploadForm");
const statusEl = document.getElementById("status");
const suggestPriceBtn = document.getElementById("suggestPriceBtn");
const productNameInput = document.getElementById("product_name");
const descriptionInput = document.getElementById("description");
const priceInput = document.getElementById("price");
const suggestionBox = document.getElementById("suggestion");

// Event listener for the main product upload form
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  statusEl.textContent = "Uploading…";
  const fd = new FormData(form);

  try {
    const res = await fetch(`${API_BASE}/upload`, {
      method: "POST",
      body: fd
    });

    const data = await res.json();
    if (!res.ok) {
      statusEl.textContent = "Upload failed: " + (data.detail || JSON.stringify(data));
      return;
    }
    statusEl.textContent = `Success — uploaded "${data.product.product_name}"`;
    form.reset();
    suggestionBox.innerHTML = ""; // Clear suggestion after successful upload
  } catch (err) {
    statusEl.textContent = "Network error: " + err.message;
  }
});

// --- NEW: Event listener for the "Suggest Price" button ---
suggestPriceBtn.addEventListener("click", async () => {
  const productName = productNameInput.value.trim();
  const description = descriptionInput.value.trim();

  if (!productName || !description) {
    alert("Please fill in the Product Name and Description first.");
    return;
  }

  suggestPriceBtn.textContent = "Thinking...";
  suggestPriceBtn.disabled = true;
  suggestionBox.innerHTML = "";

  try {
    const res = await fetch(`${API_E}/suggest-price`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        product_name: productName,
        description: description,
      }),
    });
    
    if (!res.ok) {
        const errData = await res.json();
        throw new Error(errData.detail || "Failed to get suggestion.");
    }

    const data = await res.json();
    priceInput.value = data.suggested_price;
    suggestionBox.innerHTML = `<strong>AI Suggestion:</strong> ${data.justification} <br> <em>Recommended Range: ${data.price_range}</em>`;

  } catch (err) {
    suggestionBox.textContent = "Error: " + err.message;
  } finally {
    suggestPriceBtn.textContent = "Suggest Price";
    suggestPriceBtn.disabled = false;
  }
});