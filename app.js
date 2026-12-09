const byId = id => document.getElementById(id);
const theme = byId("theme");
try { document.documentElement.classList.toggle("light", localStorage.getItem("theme") === "light"); } catch {}
theme.onclick = () => {
  const light = document.documentElement.classList.toggle("light");
  try { localStorage.setItem("theme", light ? "light" : "dark"); } catch {}
};
if (byId("q")) {
  const cards = Array.from(document.querySelectorAll("[data-tier]"));
  function filter() {
    let visible = 0;
    for (const card of cards) {
      card.hidden = !card.textContent.toLowerCase().includes(byId("q").value.trim().toLowerCase())
        || Boolean(byId("weapon").value && card.dataset.weapon !== byId("weapon").value)
        || Boolean(byId("tier").value && card.dataset.tier !== byId("tier").value);
      if (!card.hidden) visible++;
    }
    byId("count").textContent = visible + " matching skins";
  }
  document.querySelector(".filters").oninput = filter;
  filter();
}
if (byId("price")) {
  document.oninput = () => {
    const price = byId("price").valueAsNumber, qty = byId("qty").valueAsNumber;
    byId("total").textContent = price >= 0 && qty >= 1 && Number.isInteger(price) && Number.isInteger(qty) && Number.isSafeInteger(price * qty)
      ? (price * qty).toLocaleString() + " VP" : "Enter a whole price and positive quantity.";
  };
}
if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});
