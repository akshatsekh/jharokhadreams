# Jharokha Dreams website

A static website. All orders go through WhatsApp (+91 95300 53551). There is no build step, so upload this folder as it is.

## What's in the folder
| File / folder | Purpose |
|---|---|
| `index.html` | The entire site: pages, design, product data, cart |
| `img/` | Product photos (WebP, optimised) |
| `products/*.html` | One small page per product. Keeps your old Shopify product links working and gives each product its own WhatsApp/Instagram link preview |
| `og/` | The preview images shown when a link is shared on WhatsApp, Instagram or Facebook |
| `404.html` | Sends old Shopify links (`/collections/...`, `/pages/about-us`, `/policies/...`) to the matching new page |
| `logo.png`, `logo-light.png` | Your logo (the light version is for dark backgrounds) |
| `favicon-32.png`, `apple-touch-icon.png`, `icon-512.png` | Browser tab and phone home-screen icons |
| `robots.txt`, `sitemap.xml` | Search engines |

To preview it on your computer, run `python3 -m http.server 8000` in this folder and open http://localhost:8000

---

## Free hosting

### Before you switch (important)
1. **Find out where your domain is registered.** In Shopify Admin, go to Settings → Domains. If it says the domain was bought through Shopify, it is managed there. Move it to a registrar you control, such as Cloudflare Registrar, GoDaddy or Namecheap, **before** you close the Shopify store. If you bought it at GoDaddy, Hostinger or a similar registrar, you only need to change its DNS records.
2. **Export your data from Shopify first:** Orders → Export and Customers → Export.
3. **Keep Shopify running until the new site is live and you've checked it.** Then cancel the plan.

### Option A: GitHub Pages (recommended, free with HTTPS)
1. Create a free account at github.com and a new **public** repository called `jharokhadreams`.
2. Upload every file and folder from this folder (Add file → Upload files → drag everything in → Commit).
3. Go to Settings → Pages. Under Source, choose **Deploy from a branch**, branch `main`, folder `/ (root)`, then Save.
4. Check the site at `https://<your-username>.github.io/jharokhadreams/`. Old-link redirects and product preview links only work once the real domain is connected.
5. At your domain registrar, open the DNS settings and **delete the old Shopify records** (the A record `23.227.38.65` and the `www` CNAME `shops.myshopify.com`). Then add:

   | Type | Name | Value |
   |---|---|---|
   | A | @ | 185.199.108.153 |
   | A | @ | 185.199.109.153 |
   | A | @ | 185.199.110.153 |
   | A | @ | 185.199.111.153 |
   | CNAME | www | `<your-github-username>.github.io` |

6. Back in Settings → Pages, enter `jharokhadreams.com` under Custom domain and click Save (GitHub adds a `CNAME` file for you).
7. Wait up to 24 hours (usually under an hour) for the green tick, then tick **Enforce HTTPS**.

Updating later: edit or replace files on GitHub, and the site updates in about a minute.

### Option B: Cloudflare Pages (free, unlimited traffic)
1. Create a free account at cloudflare.com, add your domain, and switch your registrar's nameservers to the two Cloudflare gives you.
2. Go to Workers & Pages → Create → Pages → **Upload assets**, and drag in this folder.
3. Under Custom domains, add `jharokhadreams.com` and `www.jharokhadreams.com`.

Updating later: upload the folder again.

### After it's live
- Add the free Cloudflare Web Analytics or Google Analytics to see visitor numbers. Shopify's analytics go away when you leave Shopify.
- In Google Search Console, add the domain and submit `https://jharokhadreams.com/sitemap.xml`.
- If you share a link before you've checked it, WhatsApp may cache an old preview. Test new links first.

---

## Editing products
Products, sizes and prices live in **`products.json`**. The website and the payment server both read this one file, so a price change there applies everywhere.
Each size is written as `["24 × 36 in", width, height, price]`, with an optional 5th number for the crossed-out "was" price.
After adding or renaming a product, run `python3 tools/build_pages.py` (or ask Claude) to regenerate the product link pages and share images.

## Online payments (Razorpay)
Online checkout is built in but **switched off** until the steps below are done. While it's off, the cart offers WhatsApp ordering only.

How it works: the cart collects delivery details, and the **Cloudflare Worker** in `worker/checkout-worker.js` works out the total from `products.json` and creates the Razorpay order. Razorpay's window then takes the payment, and the Worker checks the payment signature. Your Razorpay Key Secret only ever lives inside Cloudflare.

### 1. Razorpay settings (dashboard.razorpay.com)
- **Account & Settings → Payment capture:** set to **Automatic**, so payments don't need approving by hand.
- **Account & Settings → Website and app details:** make sure `https://jharokhadreams.com` is listed.
- **Account & Settings → API Keys:** generate **Test** keys first. You'll need the Key ID and Key Secret in step 2. Don't paste them into chat or GitHub.

### 2. Create the Worker (free)
1. Sign up at dash.cloudflare.com (the free plan is enough).
2. **Workers & Pages → Create → Create Worker.** Name it `jharokha-checkout`, then click **Deploy**.
3. Click **Edit code**, delete everything, paste the whole of `worker/checkout-worker.js`, and click **Deploy**.
4. **Settings → Variables and Secrets → Add:**
   - `RZP_KEY_ID`: type **Text**, value your Key ID (`rzp_test_…`)
   - `RZP_KEY_SECRET`: type **Secret**, value your Key Secret
   
   Then click **Deploy**.
5. Copy the Worker's address, for example `https://jharokha-checkout.yourname.workers.dev`.

### 3. Switch it on
In `index.html`, set `const API='';` to your Worker address, for example `const API='https://jharokha-checkout.yourname.workers.dev';`. Or send the address to Claude.

### 4. Test, then go live
- With **test** keys, place an order on the site using Razorpay's test card or UPI details (listed on Razorpay's "Test Card Details" docs page). Check it appears under **Transactions → Payments** in Test mode, with the customer's address in its notes.
- Then generate **Live** keys and replace `RZP_KEY_ID` and `RZP_KEY_SECRET` in the Worker settings. Nothing changes on the website.

Every paid order shows in Razorpay under **Payments** (and Orders), with the name, phone, email, address, PIN and items in the notes. Razorpay also emails you each payment.

## Before launch
- Shipping and returns policies reflect your terms (3–10 day delivery, 3-day returns with unboxing video). Privacy and Terms are still **draft summaries** with a "Draft" notice; confirm them, then remove the notice.
