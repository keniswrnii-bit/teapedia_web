import os
from flask import Flask, jsonify, render_template, request, session

app = Flask(__name__)
app.secret_key = "teapedia-baim-serang-secret-key"

IMAGE_DIR = os.path.join(app.root_path, "static", "images")


def resolve_menu_images(items):
    files = os.listdir(IMAGE_DIR) if os.path.isdir(IMAGE_DIR) else []
    by_lower = {f.lower(): f for f in files}
    by_stem = {}
    for fname in files:
        stem, _ = os.path.splitext(fname)
        by_stem.setdefault(stem.lower(), fname)

    resolved = []
    for item in items:
        row = dict(item)
        raw = (row.get("img") or "").strip()
        if not raw:
            row["img"] = ""
            resolved.append(row)
            continue

        raw_lower = raw.lower()
        if raw_lower in by_lower:
            row["img"] = by_lower[raw_lower]
            resolved.append(row)
            continue

        base = os.path.splitext(raw)[0].lower()
        candidates = [
            f"{base}.jpeg",
            f"{base}.jpg",
            f"{base}.png",
            f"{base}.jpg.jpeg",
            base,
            base.replace("-", " "),
            item["id"].lower(),
            item["id"].lower().replace("-", " "),
        ]
        found = ""
        for cand in candidates:
            if cand in by_lower:
                found = by_lower[cand]
                break
            if cand in by_stem:
                found = by_stem[cand]
                break
        row["img"] = found
        resolved.append(row)
    return resolved


MENU_ITEMS = [
    {'id': 'rose-milk-tea', 'nama': 'Rose Milk Tea (L)', 'sub': 'MILK TEA BASE', 'kategori': 'Minuman', 'badge': 'Signature', 'harga': 25000, 'img': 'rose-milk-tea.jpg', 'desc': 'Milk tea lembut dengan harum mawar elegan (Size L).'},
    {'id': 'black-pearl-boba-milk-tea', 'nama': 'Black Pearl Boba Milk Tea (L)', 'sub': 'BOBA POPPING & PEARL', 'kategori': 'Minuman', 'badge': 'Best Seller', 'harga': 20000, 'img': 'red-bean-brown-sugar.jpeg', 'desc': 'Milk tea klasik dengan pearl hitam kenyal (Size L).'},
    {'id': 'mango-tea-boba-popping', 'nama': 'Mango Tea Boba Popping (L)', 'sub': 'BOBA POPPING & PEARL', 'kategori': 'Minuman', 'badge': 'Popping', 'harga': 20000, 'img': 'mango-popping.jpg', 'desc': 'Teh mangga manis segar dengan popping boba (Size L).'},
    {'id': 'hot-original-tea', 'nama': 'Hot Original Tea', 'sub': 'HOT & ICE TEA', 'kategori': 'Minuman', 'badge': 'Best Seller', 'harga': 15000, 'img': 'hot-original-tea.jpeg', 'desc': 'Teh hangat racikan khas Teapedia dengan aroma daun teh yang menenangkan.'},
    {'id': 'ice-original-tea', 'nama': 'Ice Original Tea', 'sub': 'HOT & ICE TEA', 'kategori': 'Minuman', 'badge': 'Segar', 'harga': 15000, 'img': 'ice-original-tea.jpeg', 'desc': 'Teh dingin menyegarkan untuk menemani cuaca Kota Serang.'},
    {'id': 'hot-earl-grey-tea', 'nama': 'Hot Earl Grey Tea', 'sub': 'HOT & ICE TEA', 'kategori': 'Minuman', 'badge': 'Aromatic', 'harga': 15000, 'img': 'hot-earl-grey-tea.jpeg', 'desc': 'Teh Earl Grey hangat dengan sentuhan citrus bergamot yang khas.'},
    {'id': 'ice-earl-grey-tea', 'nama': 'Ice Earl Grey Tea', 'sub': 'HOT & ICE TEA', 'kategori': 'Minuman', 'badge': 'Fresh', 'harga': 15000, 'img': 'ice-earl-grey-tea.jpeg', 'desc': 'Earl Grey dingin dengan aftertaste harum dan ringan.'},
    {'id': 'hot-english-breakfast-tea', 'nama': 'Hot English Breakfast Tea', 'sub': 'HOT & ICE TEA', 'kategori': 'Minuman', 'badge': 'Classic', 'harga': 15000, 'img': 'mango-tea.jpeg', 'desc': 'Teh hitam hangat berkarakter kuat dan seimbang.'},
    {'id': 'ice-english-breakfast-tea', 'nama': 'Ice English Breakfast Tea', 'sub': 'HOT & ICE TEA', 'kategori': 'Minuman', 'badge': 'Classic', 'harga': 15000, 'img': 'mix-berry-tea.jpeg', 'desc': 'English Breakfast dingin yang bersih dan menyegarkan.'},
    {'id': 'hot-blackcurrant-tea', 'nama': 'Hot Blackcurrant Tea', 'sub': 'HOT & ICE TEA', 'kategori': 'Minuman', 'badge': 'Fruity', 'harga': 15000, 'img': 'hot-blackcurrant-tea.jpeg', 'desc': 'Teh hangat dengan aroma blackcurrant manis-asam lembut.'},
    {'id': 'ice-blackcurrant-tea', 'nama': 'Ice Blackcurrant Tea', 'sub': 'HOT & ICE TEA', 'kategori': 'Minuman', 'badge': 'Fruity', 'harga': 15000, 'img': 'ice-blackcurrant-tea.jpeg', 'desc': 'Blackcurrant tea dingin yang segar di tenggorokan.'},
    {'id': 'ice-strawberry-tea', 'nama': 'Ice Strawberry Tea', 'sub': 'HOT & ICE TEA', 'kategori': 'Minuman', 'badge': 'Fresh', 'harga': 15000, 'img': 'ice-strawberry-tea.jpeg', 'desc': 'Perpaduan teh dingin dan kesegaran stroberi.'},
    {'id': 'lychee-tea-machiato', 'nama': 'Lychee Tea Machiato (L)', 'sub': 'MACHIATO TEA', 'kategori': 'Minuman', 'badge': 'Creamy', 'harga': 20000, 'img': 'lychee-popping.jpg', 'desc': 'Teh leci ukuran Large dengan lapisan macchiato gurih-lembut.'},
    {'id': 'blackcurrant-tea-machiato', 'nama': 'Blackcurrant Tea Machiato (L)', 'sub': 'MACHIATO TEA', 'kategori': 'Minuman', 'badge': 'Creamy', 'harga': 20000, 'img': 'blackcurrant-tea-machiato.jpeg', 'desc': 'Blackcurrant tea ukuran Large berpadu foam macchiato.'},
    {'id': 'honey-earl-grey-tea-machiato', 'nama': 'Honey Earl Grey Tea Machiato (L)', 'sub': 'MACHIATO TEA', 'kategori': 'Minuman', 'badge': 'Favorit', 'harga': 20000, 'img': 'honey-earl-grey-tea-machiato.jpeg', 'desc': 'Earl Grey dan madu dengan topping macchiato lembut (Size L).'},
    {'id': 'grass-jelly-milk-tea', 'nama': 'Grass Jelly Milk Tea (L)', 'sub': 'SMOOTH TEA', 'kategori': 'Minuman', 'badge': 'Favorit', 'harga': 20000, 'img': 'grass-jelly-milk-tea.jpeg', 'desc': 'Milk tea lembut dengan cincau hitam kenyal (Size L).'},
    {'id': 'grass-jelly-choco-milk-tea', 'nama': 'Grass Jelly Choco Milk Tea (L)', 'sub': 'SMOOTH TEA', 'kategori': 'Minuman', 'badge': 'Best Seller', 'harga': 20000, 'img': 'grass-jelly-choco.jpg', 'desc': 'Cokelat susu dengan cincau lembut dan tekstur creamy (Size L).'},
    {'id': 'grass-jelly-caramel-milk-tea', 'nama': 'Grass Jelly Caramel Milk Tea (L)', 'sub': 'SMOOTH TEA', 'kategori': 'Minuman', 'badge': 'Caramel', 'harga': 20000, 'img': 'grass-jelly-caramel-milk-tea.jpeg', 'desc': 'Karamel manis-gurih berpadu milk tea dan cincau (Size L).'},
    {'id': 'lychee-tea-boba-popping', 'nama': 'Lychee Tea Boba Popping (L)', 'sub': 'BOBA POPPING & PEARL', 'kategori': 'Minuman', 'badge': 'Popping', 'harga': 20000, 'img': 'Signature-lemon-tea.jpeg', 'desc': 'Teh leci segar dengan boba popping yang meletup (Size L).'},
    {'id': 'strawberry-tea-boba-popping', 'nama': 'Strawberry Tea Boba Popping (L)', 'sub': 'BOBA POPPING & PEARL', 'kategori': 'Minuman', 'badge': 'Popping', 'harga': 20000, 'img': 'strawberry-tea-boba-popping.jpeg', 'desc': 'Teh stroberi dengan popping boba segar (Size L).'},
    {'id': 'honey-earl-grey-boba-milk-tea', 'nama': 'Honey Earl Grey Boba Milk Tea (L)', 'sub': 'BOBA POPPING & PEARL', 'kategori': 'Minuman', 'badge': 'Signature', 'harga': 20000, 'img': 'honey-earl-grey-boba-milk-tea.jpeg', 'desc': 'Earl Grey milk tea dengan sentuhan madu dan boba (Size L).'},
    {'id': 'salted-caramel-boba-milk-tea', 'nama': 'Salted Caramel Boba Milk Tea (L)', 'sub': 'BOBA POPPING & PEARL', 'kategori': 'Minuman', 'badge': 'Favorit', 'harga': 20000, 'img': 'salted-caramel-boba.jpg', 'desc': 'Salted caramel milk tea dengan boba kenyal (Size L).'},
    {'id': 'nestle-lychee-tea', 'nama': 'Nestle Lychee Tea (L)', 'sub': 'NESTLE & POWDER BASE', 'kategori': 'Minuman', 'badge': 'Fresh', 'harga': 25000, 'img': 'nestle-lychee-tea.jpeg', 'desc': 'Racikan leci berbasis Nestle yang ringan dan segar (Size L).'},
    {'id': 'nestle-blackcurrant-tea', 'nama': 'Nestle Blackcurrant Tea (L)', 'sub': 'NESTLE & POWDER BASE', 'kategori': 'Minuman', 'badge': 'Fruity', 'harga': 20000, 'img': 'nestle-blackcurrant-tea.jpeg', 'desc': 'Blackcurrant berbasis Nestle dengan rasa pekat (Size L).'},
    {'id': 'nestle-taro', 'nama': 'Nestle Taro (L)', 'sub': 'NESTLE & POWDER BASE', 'kategori': 'Minuman', 'badge': 'Creamy', 'harga': 25000, 'img': 'nestle-taro.jpeg', 'desc': 'Minuman taro lembut dan manis pas (Size L).'},
    {'id': 'nestle-chocolate', 'nama': 'Nestle Chocolate (L)', 'sub': 'NESTLE & POWDER BASE', 'kategori': 'Minuman', 'badge': 'Choco', 'harga': 25000, 'img': 'nestle-chocolate.jpeg', 'desc': 'Cokelat pekat berbasis Nestle untuk pecinta cokelat (Size L).'},
    {'id': 'red-velvet', 'nama': 'Red Velvet', 'sub': 'SPECIALTY SERIES', 'kategori': 'Minuman', 'badge': 'Favorit', 'harga': 20000, 'img': 'red-velvet.jpeg', 'desc': 'Rasa red velvet creamy dengan sentuhan cokelat halus.'},
    {'id': 'mix-fruit-tea', 'nama': 'Mix Fruit Tea (L)', 'sub': 'OTENTIK TEH', 'kategori': 'Minuman', 'badge': 'Otentik', 'harga': 20000, 'img': 'mix-fruit-tea.jpeg', 'desc': 'Teh buah segar dengan kombinasi rasa tropis (Size L).'},
    {'id': 'sunset-tea', 'nama': 'Sunset Tea (L)', 'sub': 'OTENTIK TEH', 'kategori': 'Minuman', 'badge': 'Signature', 'harga': 25000, 'img': 'sunset-fruit.jpg', 'desc': 'Teh gradasi hangat dengan kesegaran buah (Size L).'},
    {'id': 'coco-banana-milk-tea', 'nama': 'Coco Banana Milk Tea (L)', 'sub': 'SOY MILK TEA', 'kategori': 'Minuman', 'badge': 'Soy Base', 'harga': 20000, 'img': 'coco-banana-milk-tea.jpeg', 'desc': 'Soy milk tea dengan aroma pisang dan cokelat (Size L).'},
    {'id': 'orange-soy-milk', 'nama': 'Orange Soy Milk (L)', 'sub': 'SOY MILK TEA', 'kategori': 'Minuman', 'badge': 'Soy Base', 'harga': 20000, 'img': 'orange-soy-milk.jpeg', 'desc': 'Susu kedelai segar berpadu rasa jeruk (Size L).'},
    {'id': 'choco-lover-soy', 'nama': 'Choco Lover (L)', 'sub': 'SOY MILK TEA', 'kategori': 'Minuman', 'badge': 'Soy Base', 'harga': 20000, 'img': 'choco-lover-soy.jpeg', 'desc': 'Minuman cokelat intens dengan sentuhan soy milk (Size L).'},
    {'id': 'orange-tea', 'nama': 'Orange Tea (L)', 'sub': 'ABC HEINZ', 'kategori': 'Minuman', 'badge': 'Segar', 'harga': 20000, 'img': 'orange-tea.jpeg', 'desc': 'Teh jeruk segar ukuran Large.'},
    {'id': 'vanilla-milk-tea', 'nama': 'Vanilla Milk Tea (L)', 'sub': 'MILK TEA BASE', 'kategori': 'Minuman', 'badge': 'Classic', 'harga': 20000, 'img': 'vanilla-milk-tea.jpeg', 'desc': 'Milk tea lembut dengan aroma vanila (Size L).'},
    {'id': 'blue-sky-milk-tea', 'nama': 'Blue Sky Milk Tea (L)', 'sub': 'MILK TEA BASE', 'kategori': 'Minuman', 'badge': 'Unique', 'harga': 20000, 'img': 'blue-sky-milk-tea.jpeg', 'desc': 'Milk tea unik dengan tampilan biru cerah (Size L).'},
    {'id': 'french-fries', 'nama': 'French Fries', 'sub': 'SNACK & MIE', 'kategori': 'Camilan', 'badge': 'Hangat', 'harga': 15000, 'img': 'french-fries.jpeg', 'desc': 'Kentang goreng hangat, pas untuk teman ngeteh.'},
    {'id': 'sosis-goreng', 'nama': 'Sosis Goreng', 'sub': 'SNACK & MIE', 'kategori': 'Camilan', 'badge': 'Hangat', 'harga': 20000, 'img': 'sosis-goreng.jpeg', 'desc': 'Sosis goreng gurih renyah di luar.'},
    {'id': 'fish-roll', 'nama': 'Fish Roll', 'sub': 'SNACK & MIE', 'kategori': 'Camilan', 'badge': 'Hangat', 'harga': 15000, 'img': 'fish-roll.jpeg', 'desc': 'Fish roll goreng hangat yang gurih.'},
    {'id': 'risol', 'nama': 'Risol', 'sub': 'SNACK & MIE', 'kategori': 'Camilan', 'badge': 'Favorit', 'harga': 15000, 'img': 'risol.jpeg', 'desc': 'Risol hangat dengan isian gurih.'},
    {'id': 'otak-otak-goreng', 'nama': 'Otak-Otak Goreng', 'sub': 'SNACK & MIE', 'kategori': 'Camilan', 'badge': 'Hangat', 'harga': 25000, 'img': 'otak-otak-goreng.jpeg', 'desc': 'Otak-otak goreng renyah dan nikmat.'},
    {'id': 'dimsum', 'nama': 'Dimsum', 'sub': 'SNACK & MIE', 'kategori': 'Camilan', 'badge': 'Best Seller', 'harga': 20000, 'img': 'dimsum.jpeg', 'desc': 'Dimsum hangat untuk camilan santai.'},
    {'id': 'pempek-palembang', 'nama': 'Pempek Palembang', 'sub': 'SNACK & MIE', 'kategori': 'Camilan', 'badge': 'Khas', 'harga': 24000, 'img': 'pempek-palembang.jpeg', 'desc': 'Pempek Palembang disajikan hangat dengan kuah cuko.'},
    {'id': 'mie-rebus', 'nama': 'Mie Rebus', 'sub': 'SNACK & MIE', 'kategori': 'Camilan', 'badge': 'Hangat', 'harga': 20000, 'img': 'mie rebus.jpeg', 'desc': 'Mie kuah hangat yang mengenyangkan.'},
    {'id': 'mie-goreng', 'nama': 'Mie Goreng', 'sub': 'SNACK & MIE', 'kategori': 'Camilan', 'badge': 'Hangat', 'harga': 20000, 'img': 'mie goreng.jpeg', 'desc': 'Mie goreng gurih klasik untuk nongkrong.'},
]

TOPPING_ITEMS = [
    {"nama": "Jelly Plain", "harga": 5000},
    {"nama": "Honey Boba Popping", "harga": 5000},
    {"nama": "Boba Pearl", "harga": 5000},
    {"nama": "Grass Jelly", "harga": 5000},
    {"nama": "Cream Cheese", "harga": 5000},
    {"nama": "Buah Apel Malang", "harga": 6000},
    {"nama": "Buah Strawberry", "harga": 6000},
    {"nama": "Strawberry Ice Cream", "harga": 6000},
    {"nama": "Chocolate Ice Cream", "harga": 6000},
]

MENU_BY_ID = {item["id"]: item for item in MENU_ITEMS}


@app.template_filter("rupiah")
def format_rupiah(value):
    return f"Rp {int(value):,}".replace(",", ".")


def _build_cart_payload():
    cart = session.get("cart")
    if not isinstance(cart, dict):
        cart = {}
        session["cart"] = cart

    items = []
    total_qty = 0
    total_harga = 0

    for item_id, row in list(cart.items()):
        menu_item = MENU_BY_ID.get(item_id)
        if not menu_item:
            del cart[item_id]
            continue
        qty = max(1, int(row.get("qty", 1)))
        subtotal = menu_item["harga"] * qty
        total_qty += qty
        total_harga += subtotal
        items.append({
            "id": item_id,
            "nama": menu_item["nama"],
            "harga": menu_item["harga"],
            "harga_fmt": format_rupiah(menu_item["harga"]),
            "qty": qty,
            "subtotal": subtotal,
            "subtotal_fmt": format_rupiah(subtotal),
        })

    session.modified = True
    return {
        "items": items,
        "cart_count": total_qty,
        "total_harga": total_harga,
        "total_harga_fmt": format_rupiah(total_harga),
    }


@app.context_processor
def inject_cart_count():
    return {"cart_count": _build_cart_payload()["cart_count"]}


@app.route("/")
def index():
    featured = resolve_menu_images(MENU_ITEMS[:3])
    return render_template("index.html", featured=featured)


@app.route("/menu")
def menu():
    items = resolve_menu_images(MENU_ITEMS)
    return render_template("menu.html", items=items, toppings=TOPPING_ITEMS)


@app.route("/kontak")
def kontak():
    return render_template("kontak.html")


@app.route("/api/cart", methods=["GET"])
def api_cart_get():
    return jsonify({"ok": True, **_build_cart_payload()})


@app.route("/api/cart/add", methods=["POST"])
def api_cart_add():
    data = request.get_json(silent=True) or request.form or {}
    item_id = str(data.get("id", "")).strip()
    if item_id not in MENU_BY_ID:
        return jsonify({"ok": False, "message": "Menu tidak ditemukan."}), 404

    cart = session.setdefault("cart", {})
    if not isinstance(cart, dict):
        cart = {}
    cart[item_id] = {"qty": int(cart.get(item_id, {}).get("qty", 0)) + 1}
    session["cart"] = cart
    session.modified = True
    return jsonify({"ok": True, **_build_cart_payload()})


@app.route("/api/cart/update", methods=["POST"])
def api_cart_update():
    data = request.get_json(silent=True) or request.form or {}
    item_id = str(data.get("id", "")).strip()
    delta = int(data.get("delta", 0))

    cart = session.setdefault("cart", {})
    if isinstance(cart, dict) and item_id in cart:
        new_qty = int(cart[item_id].get("qty", 1)) + delta
        if new_qty <= 0:
            del cart[item_id]
        else:
            cart[item_id]["qty"] = new_qty
        session.modified = True

    return jsonify({"ok": True, **_build_cart_payload()})

@app.route("/api/cart/clear", methods=["POST"])
def api_cart_clear():
    session["cart"] = {}
    session.modified = True
    return jsonify({"ok": True, **_build_cart_payload()})


if __name__ == "__main__":
    app.run(debug=True)