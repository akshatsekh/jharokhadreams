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
Products are in the `P` list near the top of the `<script>` in `index.html`. Each size is written as
`['24 × 36 in', width, height, price]`, with an optional 5th number for the crossed-out "was" price.
If you add or rename a product, also add its photos to `img/` as `name-1.webp`, `name-1-s.webp` and so on,
and ask for the product link pages and preview images to be regenerated.

## Before launch
- Policies reflect your terms: 7–14 day delivery (handmade to order), cancellation within 24 hours of ordering with a full refund, no returns except damage in delivery (report within 3 days with an unboxing video that shows the shipping label). Privacy and Terms are short summaries; have them reviewed if you add online payments.
- You have promised to message every customer on WhatsApp with tracking when their painting ships.
