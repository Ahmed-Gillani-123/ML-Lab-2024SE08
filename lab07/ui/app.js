// Set API_BASE if the API runs on another host/port.
const API_BASE = "http://127.0.0.1:8000";
const form = document.querySelector("#car-form");
const modelSelect = document.querySelector("#model");
const fuelSelect = document.querySelector("#fuel");
const statusBox = document.querySelector("#status");
const resultBox = document.querySelector("#result");
const submitButton = document.querySelector("#submit");

async function loadOptions() {
  try {
    const response = await fetch(`${API_BASE}/options`);
    if (!response.ok) throw new Error(`API returned ${response.status}`);
    const options = await response.json();
    modelSelect.innerHTML = options.models.map(x => `<option value="${x}">${x}</option>`).join("");
    fuelSelect.innerHTML = options.fuels.map(x => `<option value="${x}">${x}</option>`).join("");
    document.querySelector("#year").min = options.year_min;
    document.querySelector("#year").max = options.year_max;
    document.querySelector("#km").min = options.km_min;
    document.querySelector("#km").max = options.km_max;
    statusBox.textContent = "";
  } catch (error) {
    statusBox.textContent = `Cannot connect to the API. Start it first: ${error.message}`;
  }
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  resultBox.hidden = true; submitButton.disabled = true;
  statusBox.textContent = "Getting estimate…";
  const payload = {
    model: modelSelect.value,
    year: Number(document.querySelector("#year").value),
    km: Number(document.querySelector("#km").value),
    fuel: fuelSelect.value
  };
  try {
    const response = await fetch(`${API_BASE}/predict`, {
      method: "POST", headers: {"Content-Type":"application/json"},
      body: JSON.stringify(payload)
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
    document.querySelector("#price").textContent =
  `PKR ${data.estimated_price_pkr.toLocaleString("en-PK")} (${data.estimated_price_lakh.toFixed(2)} lakh)`;
    document.querySelector("#detail").textContent =
      `${data.model} · ${data.year} · ${data.km.toLocaleString()} km · ${data.fuel}`;
   document.querySelector("#warning").textContent = data.note || "";
    resultBox.hidden = false; statusBox.textContent = "";
  } catch (error) {
    statusBox.textContent = `Could not estimate: ${error.message}`;
  } finally { submitButton.disabled = false; }
});
loadOptions();
