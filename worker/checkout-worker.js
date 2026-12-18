/**
 * Jharokha Dreams – Razorpay checkout server (Cloudflare Worker)
 *
 * What it does
 *   POST /create-order  Works out the order total from the live price list
 *                       (https://jharokhadreams.com/products.json), never from the
 *                       browser, and creates a Razorpay order for that amount.
 *   POST /verify        Checks Razorpay's payment signature, so a payment
 *                       can't be faked from the browser.
 *
 * Settings (Cloudflare → your Worker → Settings → Variables and Secrets)
 *   RZP_KEY_ID      Text    Your Razorpay Key ID (rzp_test_… while testing, rzp_live_… when live)
 *   RZP_KEY_SECRET  Secret  Your Razorpay Key Secret. Add it as type "Secret". Never put it in this file.
 *   SITE            Text    Optional. Defaults to https://jharokhadreams.com
 */

const ALLOWED_ORIGINS = [
  'https://jharokhadreams.com',
  'https://www.jharokhadreams.com',
  'http://localhost:8000',
];

export default {
  async fetch(request, env) {
    const origin = request.headers.get('Origin') || '';
    const cors = {
      'Access-Control-Allow-Origin': ALLOWED_ORIGINS.includes(origin) ? origin : ALLOWED_ORIGINS[0],
      'Access-Control-Allow-Methods': 'POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
      'Vary': 'Origin',
    };
    const json = (body, status = 200) =>
      new Response(JSON.stringify(body), { status, headers: { ...cors, 'Content-Type': 'application/json' } });

    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors });
    if (request.method !== 'POST') return json({ error: 'Not found' }, 404);
    if (!env.RZP_KEY_ID || !env.RZP_KEY_SECRET) return json({ error: 'Payments are not set up yet. Please order on WhatsApp.' }, 500);

    const path = new URL(request.url).pathname;
    let body;
    try { body = await request.json(); } catch { return json({ error: 'Invalid request' }, 400); }

    if (path === '/create-order') return createOrder(body, env, json);
    if (path === '/verify') return verify(body, env, json);
    return json({ error: 'Not found' }, 404);
  },
};

async function createOrder(body, env, json) {
  const site = (env.SITE || 'https://jharokhadreams.com').replace(/\/$/, '');
  const res = await fetch(site + '/products.json', { cf: { cacheTtl: 120 } });
  if (!res.ok) return json({ error: 'Could not load prices. Please try again.' }, 502);
  const products = Object.fromEntries((await res.json()).map(p => [p.h, p]));

  const items = Array.isArray(body.items) ? body.items : [];
  if (!items.length || items.length > 20) return json({ error: 'Your cart is empty.' }, 400);

  let total = 0;
  const lines = [];
  for (const it of items) {
    const p = products[it.h];
    const v = p && p.v[it.v];
    const q = Number(it.q);
    if (!v || !Number.isInteger(q) || q < 1 || q > 10) return json({ error: 'An item in your cart is no longer available. Please refresh the page.' }, 400);
    total += v[3] * q;
    lines.push(`${p.n} (${v[0]}) x${q}`);
  }

  const c = body.customer || {};
  const clip = (s, n = 250) => String(s || '').replace(/\s+/g, ' ').trim().slice(0, n);
  if (!clip(c.name) || !/^[6-9]\d{9}$/.test(String(c.phone)) || !/^\d{6}$/.test(String(c.pin)) || !clip(c.address)) {
    return json({ error: 'Please check your delivery details.' }, 400);
  }

  const itemsText = lines.join('; ');
  const notes = {
    customer_name: clip(c.name),
    phone: clip(c.phone),
    email: clip(c.email),
    address: clip(c.address),
    city: clip(c.city),
    pin_code: clip(c.pin),
    items: clip(itemsText),
  };
  if (itemsText.length > 250) notes.items_more = clip(itemsText.slice(250));

  const rz = await fetch('https://api.razorpay.com/v1/orders', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: 'Basic ' + btoa(`${env.RZP_KEY_ID}:${env.RZP_KEY_SECRET}`),
    },
    body: JSON.stringify({
      amount: total * 100, // paise
      currency: 'INR',
      receipt: 'jd_' + Date.now(),
      notes,
    }),
  });
  const order = await rz.json();
  if (!rz.ok) return json({ error: 'Could not start the payment. Please try again or order on WhatsApp.' }, 502);

  return json({ id: order.id, amount: order.amount, key: env.RZP_KEY_ID });
}

async function verify(body, env, json) {
  const { razorpay_order_id: o, razorpay_payment_id: p, razorpay_signature: s } = body || {};
  if (!o || !p || !s) return json({ ok: false }, 400);
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(env.RZP_KEY_SECRET), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign('HMAC', key, new TextEncoder().encode(`${o}|${p}`));
  const hex = [...new Uint8Array(sig)].map(b => b.toString(16).padStart(2, '0')).join('');
  return json({ ok: hex === s });
}
