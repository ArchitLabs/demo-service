// The quote form: sends the order to POST /api/quote and shows the answer.

const form = document.getElementById("quote");
const out = {
  subtotal: document.getElementById("subtotal"),
  discount: document.getElementById("discount"),
  shipping: document.getElementById("shipping"),
  total: document.getElementById("total"),
};
const error = document.getElementById("error");

function money(dollars) {
  return "$" + dollars.toFixed(2);
}

function render(q) {
  out.subtotal.textContent = money(q.subtotal);
  out.discount.textContent = q.discount ? "-" + money(q.discount) : "none";
  out.shipping.textContent = q.shippingCost === 0 ? "Free" : money(q.shippingCost);
  out.total.textContent = money(q.total);
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  error.textContent = "";
  const order = {
    sku: form.sku.value,
    quantity: Number(form.quantity.value),
    coupon: form.coupon.value,
  };
  const answer = await fetch("/api/quote", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(order),
  });
  const q = await answer.json();
  if (!answer.ok) {
    error.textContent = q.error;
    return;
  }
  render(q);
});
