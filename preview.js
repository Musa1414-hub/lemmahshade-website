(() => {
  const productKey = "everythingleemah-static-products";
  const cartKey = "everythingleemah-static-cart";
  const catalogVersionKey = "everythingleemah-static-catalog-version";
  const legacyProducts = [
    {
      id: "1",
      name: "The Leemah Edit",
      image: "static/images/sunglasses-01.svg",
      description: "A timeless oversized silhouette with softly sculpted frames. Made for sunlit afternoons and a confident everyday look.",
    },
    {
      id: "2",
      name: "Golden Hour",
      image: "static/images/sunglasses-02.svg",
      description: "A refined cat-eye frame with a warm, golden attitude. An effortless statement from brunch to the beach.",
    },
    {
      id: "3",
      name: "Sunday Muse",
      image: "static/images/sunglasses-03.svg",
      description: "Clean lines and a modern finish meet all-day comfort in this polished, easy-to-style essential.",
    },
  ];
  const defaultProducts = [
    {
      id: "1",
      name: "Everyday Classic",
      price: 899,
      image: "static/images/everyday-classic.webp",
      description: "A polished black full-rim optical frame with softly squared lenses and a slim bridge.",
    },
    {
      id: "2",
      name: "Studio Square",
      price: 749,
      image: "static/images/studio-square.webp",
      description: "A glossy black square frame with sculpted edges and a bold, balanced profile.",
    },
    {
      id: "3",
      name: "Modern Detail",
      price: 799,
      image: "static/images/modern-detail-card.png",
      description: "A geometric black optical frame with clear lenses and subtle silver temple accents.",
    },
    {
      id: "4",
      name: "Silverline Metal",
      price: 799,
      image: "static/images/silverline-optical.jpeg",
      description: "A fine silver-tone metal optical frame with rounded rectangular lenses and adjustable nose pads.",
    },
    {
      id: "5",
      name: "Tortoise Cat-Eye",
      price: 849,
      image: "static/images/tortoise-cat-eye.jpeg",
      description: "A slim tortoiseshell cat-eye optical frame with an upswept outer corner and polished temples.",
    },
    {
      id: "6",
      name: "Havana Oval",
      price: 899,
      image: "static/images/havana-oval-optical.jpeg",
      description: "A warm tortoiseshell oval optical frame with a softly rounded front and sculpted temples.",
    },
    {
      id: "7",
      name: "Tortoise Accent Sun",
      price: 999,
      image: "static/images/tortoise-accent-sun.jpeg",
      description: "A bold square sunglass frame with transparent warm-toned rims, tortoiseshell accents, and dark lenses.",
    },
    {
      id: "8",
      name: "Noir Cat-Eye Sun",
      price: 1099,
      image: "static/images/black-cat-eye-sun.jpeg",
      description: "A glossy black cat-eye sunglass frame with dark lenses and gold-tone temple details.",
    },
    {
      id: "9",
      name: "Cocoa Oval Sun",
      price: 1199,
      image: "static/images/cocoa-oval-sun.jpeg",
      description: "A deep burgundy oval sunglass frame with warm brown lenses and a gold-tone temple accent.",
    },
    {
      id: "10",
      name: "Noir & Gold Optical",
      price: 1099,
      image: "static/images/black-gold-optical.jpeg",
      description: "A black rectangular optical frame with clear lenses and gold-tone metal temples.",
    },
    {
      id: "11",
      name: "Noir Statement Sun",
      price: 999,
      image: "static/images/noir-statement-sun.webp",
      description: "A sculptural black rectangular sunglass frame with dark lenses and a bold full-rim front.",
    },
    {
      id: "12",
      name: "Structured Black Optical",
      price: 899,
      image: "static/images/structured-black-optical.webp",
      description: "A classic black rectangular optical frame with clear lenses and a strong full-rim silhouette.",
    },
    {
      id: "13",
      name: "Petal Pink Optical",
      price: 849,
      image: "static/images/petal-pink-optical.webp",
      description: "A translucent blush pink cat-eye optical frame with clear lenses and gold-tone temple hinges.",
    },
    {
      id: "14",
      name: "GG cat eye",
      price: 380,
      image: "static/images/products/8330d87670a6f3a1-IMG_7037.jpeg",
      description: "These sunglasses have a Cat-Eye / Butterfly frame shape with a slightly rounded design.",
    },
    {
      id: "15",
      name: "Ysl",
      price: 380,
      image: "static/images/products/33fc41a0e3971564-IMG_6055.jpeg",
      description: "Oval shape, can also be used as prescription sunglasses.",
    },
    {
      id: "16",
      name: "Purple GG cat eye",
      price: 380,
      image: "static/images/products/ed9dd2bb6e120d3d-IMG_7036.jpeg",
      description: "These sunglasses have a Cat-Eye / Butterfly frame shape with a slightly rounded design; prescription worthy.",
    },
    {
      id: "17",
      name: "Prada blue light blocking",
      price: 380,
      image: "static/images/products/ddd540f3d717ca1a-IMG_6623.jpeg",
      description: "Oversized tortoiseshell cat-eye frames.",
    },
    {
      id: "18",
      name: "GG",
      price: 380,
      image: "static/images/products/894c9d12f9f3e13e-F3E7BF31-7F1B-4D4F-9121-BDF45ECE35E7.png",
      description: "Crystal transparent butterfly frames, also suitable for prescription sunglasses.",
    },
    {
      id: "19",
      name: "Prada",
      price: 380,
      image: "static/images/products/2016a14b10724402-IMG_6053.jpeg",
      description: "Oversized black geometric frames with wide, bold black arms and gold Prada detailing.",
    },
    {
      id: "20",
      name: "Unisex Chromeheart",
      price: 350,
      image: "static/images/products/8cde1ca998b7b3f7-IMG_7047.jpeg",
      description: "Black and silver semi-rimless rectangular frames.",
    },
    {
      id: "21",
      name: "Chromeheart",
      price: 350,
      image: "static/images/products/39ead2b72096f57a-IMG_7046.jpeg",
      description: "Luxury tortoiseshell square frames.",
    },
    {
      id: "22",
      name: "Maybach",
      price: 380,
      image: "static/images/products/1c08492f0673f3ea-IMG_7052.jpeg",
      description: "Gunmetal oversized square aviators with a bold, sophisticated, sporty look.",
    },
    {
      id: "23",
      name: "Tomford",
      price: 350,
      image: "static/images/products/8e2ff2c951289e18-IMG_7048.jpeg",
      description: "Elegant sunglasses with dark reddish lenses.",
    },
    {
      id: "24",
      name: "TM 2",
      price: 350,
      image: "static/images/products/bd2d4fa6f4495abb-IMG_7050.jpeg",
      description: "Gold-yellow mirrored tinted lenses in a double aviator style.",
    },
  ];
  const memoryStore = new Map();

  function readStore(key, fallback) {
    try {
      const saved = window.localStorage.getItem(key);
      return saved ? JSON.parse(saved) : fallback;
    } catch (error) {
      console.warn("Browser storage is unavailable for this file preview.", error);
      return memoryStore.get(key) ?? fallback;
    }
  }

  function writeStore(key, value) {
    memoryStore.set(key, value);
    try {
      window.localStorage.setItem(key, JSON.stringify(value));
    } catch (error) {
      console.warn("Changes will only last for this preview session.", error);
    }
  }

  function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, (character) => ({
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      "\"": "&quot;",
      "'": "&#39;",
    })[character]);
  }

  function money(value) {
    return `R${Number(value).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ",")}`;
  }

  const storedProducts = readStore(productKey, null);
  const storedCatalogVersion = Number(readStore(catalogVersionKey, 0)) || 0;
  let products = Array.isArray(storedProducts) ? storedProducts : defaultProducts;
  if (Array.isArray(storedProducts) && storedCatalogVersion < 3) {
    let migrated = false;
    products = storedProducts.map((item) => {
      const retiredDefault = [
        {
          id: "14",
          name: "Cobalt Optical",
          price: 799,
          image: "static/images/cobalt-optical.webp",
          description: "A translucent deep-blue optical frame with clear lenses and a gently squared shape.",
        },
        {
          id: "15",
          name: "Sculpted Cat-Eye Optical",
          price: 899,
          image: "static/images/sculpted-cat-eye-optical.webp",
          description: "A glossy black optical frame with pronounced cat-eye corners and clear lenses.",
        },
      ].find((product) => String(product.id) === String(item.id));
      if (retiredDefault && item.image === retiredDefault.image) {
        const wasUnedited = item.name === retiredDefault.name
          && Number(item.price) === retiredDefault.price
          && item.description === retiredDefault.description;
        migrated = true;
        return wasUnedited ? null : { ...item, id: `saved-${item.id}` };
      }

      const oldProduct = legacyProducts.find(
        (legacy) => String(legacy.id) === String(item.id),
      );
      const currentProduct = defaultProducts.find(
        (product) => String(product.id) === String(item.id),
      );
      if (!oldProduct || !currentProduct || item.image !== oldProduct.image) {
        return item;
      }

      migrated = true;
      const next = { ...item, image: currentProduct.image };
      if (item.name === oldProduct.name && item.description === oldProduct.description) {
        next.name = currentProduct.name;
        next.description = currentProduct.description;
      }
      return next;
    }).filter(Boolean);
    const savedImages = new Set(products.map((item) => String(item.image)));
    const savedIds = new Set(products.map((item) => String(item.id)));
    defaultProducts.slice(3).forEach((product) => {
      if (!savedImages.has(product.image) && !savedIds.has(product.id)) {
        products.push(product);
        savedImages.add(product.image);
        savedIds.add(product.id);
        migrated = true;
      }
    });
    if (migrated) writeStore(productKey, products);
  }
  if (storedCatalogVersion < 3) writeStore(catalogVersionKey, 3);
  let cart = readStore(cartKey, {});
  if (!cart || Array.isArray(cart) || typeof cart !== "object") {
    cart = {};
  }

  function productCard(item) {
    const id = escapeHtml(item.id);
    const name = escapeHtml(item.name);
    const image = escapeHtml(item.image);
    return `
      <article class="product-card fade-in" data-product-id="${id}">
        <button class="favorite-button" type="button" data-product-id="${id}" data-product-name="${name}" aria-label="Save ${name} to your wishlist" aria-pressed="false">♡</button>
        <a class="product-image-link" href="product.html?id=${encodeURIComponent(item.id)}">
          <img src="${image}" alt="Product photo of ${name}">
          <span class="image-label">VIEW THE FRAME <span aria-hidden="true">↗</span></span>
        </a>
        <div class="product-details">
          <a href="product.html?id=${encodeURIComponent(item.id)}"><h3>${name}</h3></a>
          <span>${money(item.price)}</span>
        </div>
        <button class="quick-add-button" type="button" data-add-to-cart data-product-id="${id}">Add to bag <span aria-hidden="true">+</span></button>
      </article>`;
  }

  function renderProductGrid(items, grid) {
    if (!grid) return;
    const limit = Number(grid.dataset.productLimit);
    const shownItems = Number.isFinite(limit) && limit > 0 ? items.slice(0, limit) : items;
    grid.innerHTML = shownItems.length
      ? shownItems.map(productCard).join("")
      : '<p class="empty-note">No frames match those filters. Try another search or clear the filters.</p>';
  }

  function filteredProducts(form) {
    const query = form?.elements.q?.value.trim().toLocaleLowerCase() || "";
    const maxPrice = Number(form?.elements.max_price?.value || 0);
    const sort = form?.elements.sort?.value || "featured";
    let result = products.filter((item) => {
      const matchesQuery = !query
        || item.name.toLocaleLowerCase().includes(query)
        || item.description.toLocaleLowerCase().includes(query);
      const matchesPrice = !maxPrice || Number(item.price) <= maxPrice;
      return matchesQuery && matchesPrice;
    });

    const sorters = {
      featured: (a, b) => Number(b.id) - Number(a.id),
      "price-low": (a, b) => Number(a.price) - Number(b.price),
      "price-high": (a, b) => Number(b.price) - Number(a.price),
      name: (a, b) => a.name.localeCompare(b.name),
    };
    result.sort(sorters[sort] || sorters.featured);
    return result;
  }

  function initProductListing() {
    const grids = document.querySelectorAll("[data-product-grid]");
    if (!grids.length) return;

    const params = new URLSearchParams(window.location.search);
    const filterForm = document.querySelector("[data-preview-filters]");
    if (filterForm) {
      filterForm.elements.q.value = params.get("q") || "";
      filterForm.elements.max_price.value = params.get("max_price") || "";
      filterForm.elements.sort.value = params.get("sort") || "featured";
      const resultsLabel = document.querySelector("[data-results-label]");
      const styleCount = document.querySelector("[data-style-count]");
      const renderShop = () => {
        const result = filteredProducts(filterForm);
        renderProductGrid(result, grids[0]);
        if (resultsLabel) {
          resultsLabel.textContent = `${result.length} ${result.length === 1 ? "frame" : "frames"} to explore`;
        }
        if (styleCount) {
          styleCount.textContent = `${result.length} ${result.length === 1 ? "style" : "styles"}`;
        }
      };
      filterForm.addEventListener("submit", (event) => {
        event.preventDefault();
        const query = new URLSearchParams(new FormData(filterForm));
        window.location.search = query.toString();
      });
      renderShop();
    } else {
      grids.forEach((grid) => renderProductGrid(products, grid));
    }
  }

  function updateCartBadges() {
    const count = Object.values(cart).reduce((total, quantity) => total + Number(quantity), 0);
    document.querySelectorAll("[data-cart-count]").forEach((badge) => {
      badge.textContent = String(count);
    });
  }

  function showMessage(message) {
    const pageMessage = document.querySelector("[data-preview-message]");
    if (pageMessage) {
      pageMessage.textContent = message;
      return;
    }
    let toast = document.querySelector(".preview-toast");
    if (!toast) {
      toast = document.createElement("p");
      toast.className = "preview-toast";
      toast.setAttribute("role", "status");
      document.body.append(toast);
    }
    toast.textContent = message;
    toast.classList.add("is-visible");
    window.setTimeout(() => toast.classList.remove("is-visible"), 2200);
  }

  function renderCart() {
    const itemsContainer = document.querySelector("[data-cart-items]");
    if (!itemsContainer) return;
    const availableProducts = new Map(products.map((item) => [String(item.id), item]));
    const entries = Object.entries(cart)
      .map(([id, quantity]) => ({ item: availableProducts.get(id), id, quantity: Number(quantity) }))
      .filter((entry) => entry.item && entry.quantity > 0);
    const total = entries.reduce((sum, entry) => sum + Number(entry.item.price) * entry.quantity, 0);
    const emptyMessage = document.querySelector("[data-empty-cart]");
    const summary = document.querySelector("[data-cart-summary]");

    itemsContainer.innerHTML = entries.map(({ item, id, quantity }) => `
      <article class="cart-item">
        <a class="cart-thumb" href="product.html?id=${encodeURIComponent(id)}">
          <img src="${escapeHtml(item.image)}" alt="Product photo of ${escapeHtml(item.name)}">
        </a>
        <div class="cart-item-info">
          <a href="product.html?id=${encodeURIComponent(id)}"><h2>${escapeHtml(item.name)}</h2></a>
          <p>${money(item.price)}</p>
          <label class="quantity-form">Qty
            <input class="cart-quantity" type="number" min="1" max="99" value="${quantity}" data-quantity-id="${escapeHtml(id)}" aria-label="Quantity for ${escapeHtml(item.name)}">
          </label>
          <button class="remove-link" type="button" data-remove-from-cart="${escapeHtml(id)}">Remove</button>
        </div>
        <strong class="cart-subtotal">${money(Number(item.price) * quantity)}</strong>
      </article>`).join("");

    if (emptyMessage) emptyMessage.hidden = entries.length > 0;
    if (summary) summary.hidden = entries.length === 0;
    const totalElement = document.querySelector("[data-cart-total]");
    if (totalElement) totalElement.textContent = money(total);
    const checkout = document.querySelector("[data-checkout]");
    if (checkout) {
      const lines = entries.map(({ item, quantity }) => `${quantity} x ${item.name}`);
      const message = `Hello Everythingleemah, I would like to order: ${lines.join(", ")}. Total ${money(total)}`;
      checkout.href = `https://wa.me/27619592520?text=${encodeURIComponent(message)}`;
    }
    updateCartBadges();
  }

  function renderAdminList() {
    const list = document.querySelector("[data-admin-list]");
    if (!list) return;
    list.innerHTML = products.length ? products.map((item) => `
      <article class="admin-product-row">
        <img src="${escapeHtml(item.image)}" alt="Product photo of ${escapeHtml(item.name)}">
        <div class="admin-product-info">
          <h3>${escapeHtml(item.name)}</h3><span>${money(item.price)}</span>
          <p>${escapeHtml(item.description)}</p><small>${escapeHtml(item.image)}</small>
        </div>
        <div class="admin-row-actions">
          <button class="text-link" type="button" data-edit-product="${escapeHtml(item.id)}">Edit</button>
          <button class="remove-link" type="button" data-delete-product="${escapeHtml(item.id)}">Delete</button>
        </div>
      </article>`).join("") : '<p class="empty-note">No products yet. Add one above.</p>';
  }

  function initAdmin() {
    const form = document.querySelector("[data-preview-admin-form]");
    if (!form) return;
    const message = document.querySelector("[data-admin-message]");
    const formTitle = document.querySelector("[data-admin-form-title]");
    const submit = document.querySelector("[data-admin-submit]");
    const cancel = document.querySelector("[data-admin-cancel]");

    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const data = new FormData(form);
      const id = String(data.get("id") || "");
      const name = String(data.get("name") || "").trim();
      const price = Number(data.get("price"));
      const image = String(data.get("image") || "").trim();
      const description = String(data.get("description") || "").trim();
      if (!name || !description || !Number.isFinite(price) || price < 0
        || !/^static\/images\/[\w.-]+$/.test(image)) {
        message.textContent = "Enter a valid name, price, description, and local image path.";
        return;
      }

      const product = { id: id || String(Date.now()), name, price, image, description };
      products = id
        ? products.map((item) => String(item.id) === id ? product : item)
        : [product, ...products];
      writeStore(productKey, products);
      form.reset();
      form.elements.id.value = "";
      form.elements.image.value = "static/images/everyday-classic.webp";
      if (formTitle) formTitle.textContent = "Add a product";
      if (submit) submit.innerHTML = 'Add product <span aria-hidden="true">↗</span>';
      if (cancel) cancel.hidden = true;
      if (message) message.textContent = id ? "Preview product updated in this browser." : "Preview product added in this browser.";
      renderAdminList();
    });

    cancel?.addEventListener("click", () => {
      form.reset();
      form.elements.id.value = "";
      form.elements.image.value = "static/images/everyday-classic.webp";
      if (formTitle) formTitle.textContent = "Add a product";
      if (submit) submit.innerHTML = 'Add product <span aria-hidden="true">↗</span>';
      cancel.hidden = true;
    });

    document.querySelector("[data-admin-list]")?.addEventListener("click", (event) => {
      const editButton = event.target.closest("[data-edit-product]");
      const deleteButton = event.target.closest("[data-delete-product]");
      if (editButton) {
        const item = products.find((product) => String(product.id) === editButton.dataset.editProduct);
        if (!item) return;
        form.elements.id.value = item.id;
        form.elements.name.value = item.name;
        form.elements.price.value = item.price;
        form.elements.image.value = item.image;
        form.elements.description.value = item.description;
        if (formTitle) formTitle.textContent = "Edit product";
        if (submit) submit.innerHTML = 'Save changes <span aria-hidden="true">↗</span>';
        if (cancel) cancel.hidden = false;
        form.scrollIntoView({ behavior: "smooth", block: "start" });
      }
      if (deleteButton) {
        const item = products.find((product) => String(product.id) === deleteButton.dataset.deleteProduct);
        if (!item || !window.confirm(`Delete ${item.name} from this browser preview?`)) return;
        products = products.filter((product) => String(product.id) !== deleteButton.dataset.deleteProduct);
        writeStore(productKey, products);
        renderAdminList();
        if (message) message.textContent = "Preview product deleted from this browser.";
      }
    });

    renderAdminList();
  }

  function initProductDetail() {
    const image = document.querySelector("[data-product-image]");
    if (!image) return;
    const id = new URLSearchParams(window.location.search).get("id") || "1";
    const item = products.find((product) => String(product.id) === id);
    if (!item) {
      const title = document.querySelector("[data-product-name]");
      if (title) title.textContent = "Frame not found";
      return;
    }
    document.querySelectorAll("[data-product-name]").forEach((element) => {
      element.textContent = item.name;
    });
    image.src = item.image;
    image.alt = `Product photo of ${item.name}`;
    const imageLabel = document.querySelector("[data-product-image-label]");
    if (imageLabel) imageLabel.textContent = item.name;
    const price = document.querySelector("[data-product-price]");
    const description = document.querySelector("[data-product-description]");
    const favorite = document.querySelector(".product-favorite");
    const addButton = document.querySelector("[data-add-to-cart]");
    if (price) price.textContent = money(item.price);
    if (description) description.textContent = item.description;
    if (favorite) {
      favorite.dataset.productId = String(item.id);
      favorite.dataset.productName = item.name;
    }
    if (addButton) addButton.dataset.productId = String(item.id);
    document.title = `${item.name} | Everythingleemah`;
  }

  document.addEventListener("click", (event) => {
    const addButton = event.target.closest("[data-add-to-cart]");
    const removeButton = event.target.closest("[data-remove-from-cart]");
    if (addButton) {
      const id = String(addButton.dataset.productId);
      if (products.some((item) => String(item.id) === id)) {
        cart[id] = Math.min(Number(cart[id] || 0) + 1, 99);
        writeStore(cartKey, cart);
        renderCart();
        showMessage("Added to your bag.");
      }
    }
    if (removeButton) {
      delete cart[removeButton.dataset.removeFromCart];
      writeStore(cartKey, cart);
      renderCart();
    }
  });

  document.addEventListener("change", (event) => {
    const quantityInput = event.target.closest("[data-quantity-id]");
    if (!quantityInput) return;
    const quantity = Math.min(99, Math.max(0, Number(quantityInput.value) || 0));
    const id = quantityInput.dataset.quantityId;
    if (quantity === 0) delete cart[id];
    else cart[id] = quantity;
    writeStore(cartKey, cart);
    renderCart();
  });

  initProductListing();
  initProductDetail();
  initAdmin();
  renderCart();
  updateCartBadges();
})();
