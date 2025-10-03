const API_CHECKOUT = '/api/checkout';
const API_ANALYTICS = '/api/analytics';

const tabCheckout = document.getElementById('tab-checkout');
const tabAnalytics = document.getElementById('tab-analytics');
const viewCheckout = document.getElementById('view-checkout');
const viewAnalytics = document.getElementById('view-analytics');

tabCheckout.addEventListener('click', () => {
  tabCheckout.classList.add('active');
  tabAnalytics.classList.remove('active');
  viewCheckout.classList.add('visible');
  viewAnalytics.classList.remove('visible');
});
tabAnalytics.addEventListener('click', () => {
  tabAnalytics.classList.add('active');
  tabCheckout.classList.remove('active');
  viewAnalytics.classList.add('visible');
  viewCheckout.classList.remove('visible');
  refreshMetrics();
});

async function loadProducts() {
  const list = document.getElementById('products-list');
  list.innerHTML = 'Loading...';
  try {
    const res = await fetch(`${API_CHECKOUT}/products`);
    const products = await res.json();
    list.innerHTML = '';
    products.forEach(p => {
      const div = document.createElement('div');
      div.className = 'product-item';
      const cb = document.createElement('input');
      cb.type = 'checkbox';
      cb.value = p.name;
      const name = document.createElement('div');
      name.className = 'product-name';
      name.textContent = p.name;
      const price = document.createElement('div');
      price.className = 'product-price';
      price.textContent = `${p.unit_price.toFixed(2)}₪`;
      div.appendChild(cb);
      div.appendChild(name);
      div.appendChild(price);
      list.appendChild(div);
    });
  } catch (e) {
    list.innerHTML = 'Failed to load products';
  }
}

document.getElementById('btn-purchase').addEventListener('click', async () => {
  const supermarket = parseInt(document.getElementById('supermarket').value || '1', 10);
  const userId = document.getElementById('user-id').value.trim() || null;
  const items = Array.from(document.querySelectorAll('#products-list input[type=checkbox]:checked')).map(cb => cb.value);
  const out = document.getElementById('purchase-result');
  out.textContent = 'Submitting...';
  try {
    const res = await fetch(`${API_CHECKOUT}/purchase`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ supermarket_id: supermarket, user_id: userId, items })
    });
    const data = await res.json();
    out.textContent = JSON.stringify(data, null, 2);
  } catch (e) {
    out.textContent = 'Error submitting purchase';
  }
});

async function refreshMetrics() {
  const u = document.getElementById('metric-unique');
  const l = document.getElementById('metric-loyal');
  const t = document.getElementById('metric-top');
  u.textContent = 'Loading...';
  l.textContent = 'Loading...';
  t.textContent = 'Loading...';
  try {
    const [r1, r2, r3] = await Promise.all([
      fetch(`${API_ANALYTICS}/metrics/unique-customers`),
      fetch(`${API_ANALYTICS}/metrics/loyal-customers?min_purchases=3`),
      fetch(`${API_ANALYTICS}/metrics/top-products?top=3&include_ties=true`),
    ]);
    const j1 = await r1.json();
    const j2 = await r2.json();
    const j3 = await r3.json();
    u.textContent = j1.unique_customers ?? '—';
    l.textContent = (Array.isArray(j2) ? j2.length : '—') + ' customers';
    t.textContent = (Array.isArray(j3) ? j3.map(x => `${x.product_name} (${x.count})`).join('\n') : '—');
  } catch (e) {
    u.textContent = l.textContent = t.textContent = 'Error loading metrics';
  }
}

loadProducts();
