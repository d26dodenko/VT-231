"""Prepare the pinned upstream store and apply the lab's local changes."""

import hashlib
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
REVISION = "1f0a32adea63c9e5a06c8f6e736491db6b61ae61"
ARCHIVE_HASH = "23116198de15a9e6585d16a4dcc5b4d254c72f5db2051d87f3448fddaa6f6b1e"
ARCHIVE_URL = f"https://codeload.github.com/Sajid788/edgistify-Assignment/zip/{REVISION}"


def patch(root: Path, file: str, *changes: tuple[str, str]) -> None:
    target = root / file
    content = target.read_text(encoding="utf-8")
    for before, after in changes:
        if content.count(before) != 1:
            raise ValueError(f"{file}: expected one occurrence of {before!r}")
        content = content.replace(before, after)
    target.write_text(content, encoding="utf-8")


def apply_lab_changes(shop: Path) -> None:
    patch(shop, "backend/index.js", ('const { connection, PORT } = require("./config/db");\n', ""))
    backend = shop / "backend/index.js"
    code = backend.read_text(encoding="utf-8")
    prefix, listen, _ = code.partition("app.listen(PORT")
    if not listen:
        raise ValueError("Upstream server entry point changed")
    backend.write_text(prefix + "module.exports = app;\n", encoding="utf-8")
    patch(
        shop, "frontend/src/api/api.ts",
        ('"https://edgistify-assignment.vercel.app/api"', '"/api"'),
    )
    patch(shop, "frontend/src/index.css", ('@import "tailwindcss";', '@import "tailwindcss" source("./");'))
    patch(
        shop, "frontend/src/pages/Product.tsx",
        ('import { useState, useEffect } from "react";', 'import { useState, useEffect } from "react";\nimport { searchProducts } from "../shop-rules";'),
        ('  const [loading,', '  const [query, setQuery] = useState("");\n  const [loading,'),
        ('img1: product.images[0], // Fix incorrect image property', 'images: product.images,'),
        ('catch (error)', 'catch'),
        ('      <div className="grid', '''      <label htmlFor="product-search">Search products</label>
      <input id="product-search" type="search" className="block border rounded p-2 mb-6" value={query} onChange={(event) => setQuery(event.target.value)} />
      {searchProducts(products, query).length === 0 && <p>No products found</p>}
      <div className="grid'''),
        ('{products.map((product) => (', '{searchProducts(products, query).map((product) => ('),
    )
    patch(
        shop, "backend/models/ProductModel.js",
        ('size: { type: String, required: true },', 'size: { type: String, required: true },\n    sizes: { type: [String], default: [] },'),
    )
    patch(
        shop, "frontend/src/pages/ProductDetails.tsx",
        ('  images:string\n', '  images: string[];\n'),
        ('  img1:string;\n', ''),
        ('      img1: product.img1,', '      images: product.images,'),
    )
    patch(
        shop, "frontend/src/pages/Checkout.tsx",
        ('import { useNavigate }', 'import { cartTotal, shippingAddress } from "../shop-rules";\nimport { useNavigate }'),
        ('  img1: string;', '  images: string[];\n  productId: string;'),
        ('    cartItems.reduce((total, item) => total + item.price * item.quantity, 0);', '    cartTotal(cartItems);'),
        ('        img1: item.img1,', '        images: item.images,'),
        ('        productId: item._id,', '        productId: item.productId,'),
        ('      totalPrice: Math.round(calculateTotal()),', '      totalPrice: calculateTotal(),'),
        ('      shippingAddress: `${formData.address}, ${formData.city}, ${formData.pinCode}`,',
         '      shippingAddress: shippingAddress(formData.address, formData.city, formData.pinCode),'),
        ('${Math.round(calculateTotal())}', '${calculateTotal()}'),
        ('<label className="block text-sm', '<label htmlFor={field} className="block text-sm'),
        ('                    name={field}', '                    id={field}\n                    name={field}'),
    )
    patch(
        shop, "frontend/src/pages/Cart.tsx",
        ('import { useNavigate }', 'import { cartTotal } from "../shop-rules";\nimport { useNavigate }'),
        ('  img1: string;', '  images: string[];'),
        ('    return cartItems.reduce((total, item) => total + item.price * item.quantity, 0);', '    return cartTotal(cartItems);'),
        ('Math.round(calculateTotal())', 'calculateTotal()'),
        ('"https://th.bing.com/th/id/OIP.TkqQMVQp5xe9VFJ4e3ovWQHaFt?pid=ImgDet&w=178&h=137&c=7&dpr=1.5"', '{item.images[0]}'),
    )
    patch(
        shop, "frontend/src/pages/PlacedOrder.tsx",
        ('  img1: string;', '  images: string[];'),
        ('"https://www.sendx.io/hubfs/Email-Messages-for-Order-Confirmation-Page-v3.png"', '{product.images[0]}'),
    )
    patch(
        shop, "frontend/src/components/Navbar.tsx",
        ('    localStorage.removeItem("token");', '    localStorage.removeItem("token");\n    localStorage.removeItem("userId");'),
        ('<img className="w-28 h-12" src="https://clothisa.netlify.app/images/logo.png" alt="logo" />',
         '<span className="font-bold text-teal-700">Edgistify</span>'),
    )
    shutil.copyfile(ROOT / "src/shop-rules.ts", shop / "frontend/src/shop-rules.ts")


def main() -> None:
    cache = ROOT / ".cache"
    cache.mkdir(exist_ok=True)
    archive = Path(os.environ.get("SHOP_ARCHIVE", str(cache / f"{REVISION}.zip")))
    if not archive.is_file():
        temporary = cache / "download.zip"
        subprocess.run(["curl", "--fail", "--silent", "--show-error", "--location", "--max-time", "60",
                        "--output", str(temporary), ARCHIVE_URL], check=True)
        temporary.replace(archive)
    with archive.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != ARCHIVE_HASH:
            raise ValueError("Upstream archive SHA-256 does not match the pinned revision")

    with TemporaryDirectory(dir=ROOT) as temp:
        prepared = Path(temp) / "prepared"
        prepared.mkdir()
        with ZipFile(archive) as upstream:
            for entry in upstream.infolist():
                parts = PurePosixPath(entry.filename).parts[1:]
                if entry.is_dir() or not parts or parts[0] not in {"backend", "frontend"}:
                    continue
                if ".." in parts or any("\\" in part or ":" in part for part in parts):
                    raise ValueError(f"Unexpected zip path: {entry.filename}")
                output = prepared.joinpath(*parts)
                output.parent.mkdir(exist_ok=True, parents=True)
                output.write_bytes(upstream.read(entry))
        apply_lab_changes(prepared)
        destination = ROOT / ".shop"
        if destination.exists():
            shutil.rmtree(destination)
        prepared.replace(destination)
    print(f"Edgistify prepared at {REVISION[:12]}")


if __name__ == "__main__":
    main()
