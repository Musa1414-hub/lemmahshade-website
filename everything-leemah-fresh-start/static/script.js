document.documentElement.classList.add("js");

document.addEventListener("DOMContentLoaded", () => {
  const menuToggle = document.querySelector(".menu-toggle");
  const siteNav = document.querySelector(".site-nav");

  if (menuToggle && siteNav) {
    menuToggle.addEventListener("click", () => {
      const isOpen = siteNav.classList.toggle("is-open");
      menuToggle.setAttribute("aria-expanded", String(isOpen));
    });
  }

  const fadeElements = document.querySelectorAll(".fade-in");
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries, currentObserver) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          currentObserver.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    fadeElements.forEach((element) => observer.observe(element));
  } else {
    fadeElements.forEach((element) => element.classList.add("is-visible"));
  }

  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (!window.confirm(form.dataset.confirm)) {
        event.preventDefault();
      }
    });
  });

  const imagePathInput = document.querySelector("[data-admin-image-path]");
  const imageUploadInput = document.querySelector("[data-admin-image-upload]");
  const imagePreview = document.querySelector("[data-admin-image-preview]");
  let previewObjectUrl = "";
  const updateImagePreview = () => {
    if (!imagePreview) return;
    if (previewObjectUrl) {
      URL.revokeObjectURL(previewObjectUrl);
      previewObjectUrl = "";
    }

    const file = imageUploadInput?.files?.[0];
    if (file) {
      previewObjectUrl = URL.createObjectURL(file);
      imagePreview.src = previewObjectUrl;
      imagePreview.hidden = false;
      return;
    }

    const imagePath = imagePathInput?.value.trim();
    imagePreview.hidden = !imagePath;
    if (imagePath) imagePreview.src = imagePath;
  };
  imagePathInput?.addEventListener("input", updateImagePreview);
  imageUploadInput?.addEventListener("change", updateImagePreview);
  updateImagePreview();
  window.addEventListener("pagehide", () => {
    if (previewObjectUrl) URL.revokeObjectURL(previewObjectUrl);
  }, { once: true });

  const wishlistKey = "everythingleemah-wishlist";
  let savedIds = [];
  try {
    const storedWishlist = JSON.parse(window.localStorage.getItem(wishlistKey) || "[]");
    if (Array.isArray(storedWishlist)) {
      savedIds = [...new Set(storedWishlist.map(String))];
    }
  } catch (error) {
    console.error("Could not read the saved frames list.", error);
  }
  const isCustomerAuthenticated =
    document.body.dataset.customerAuthenticated === "true";
  if (isCustomerAuthenticated) {
    try {
      const customerWishlist = JSON.parse(
        document.body.dataset.customerWishlist || "[]"
      );
      if (Array.isArray(customerWishlist)) {
        savedIds = [...new Set(customerWishlist.map(String))];
      }
    } catch (error) {
      console.error("Could not load the account's saved frames.", error);
    }
  }

  const savedFilter = document.querySelector(".saved-filter");
  let showingSavedOnly =
    new URLSearchParams(window.location.search).get("saved") === "1" ||
    document.body.dataset.savedOnly === "true";
  const refreshWishlist = () => {
    document.querySelectorAll(".wishlist-count").forEach((count) => {
      count.textContent = String(savedIds.length);
    });

    document.querySelectorAll(".favorite-button").forEach((button) => {
      const isSaved = savedIds.includes(button.dataset.productId);
      button.textContent = isSaved ? "♥" : "♡";
      button.classList.toggle("is-saved", isSaved);
      button.setAttribute("aria-pressed", String(isSaved));
      button.setAttribute(
        "aria-label",
        `${isSaved ? "Remove" : "Save"} ${button.dataset.productName} ${isSaved ? "from" : "to"} your wishlist`
      );
    });

    let visibleCards = 0;
    document.querySelectorAll(".product-card[data-product-id]").forEach((card) => {
      const shouldShow = !showingSavedOnly || savedIds.includes(card.dataset.productId);
      card.hidden = !shouldShow;
      if (shouldShow) visibleCards += 1;
    });

    if (savedFilter) {
      savedFilter.setAttribute("aria-pressed", String(showingSavedOnly));
      savedFilter.textContent = showingSavedOnly
        ? `♥ Showing saved frames (${savedIds.length})`
        : `♡ Saved frames (${savedIds.length})`;
    }

    const emptyMessage = document.querySelector(".wishlist-empty");
    if (emptyMessage) {
      emptyMessage.hidden = !showingSavedOnly || visibleCards > 0;
    }

    const resultsLabel = document.querySelector(".results-label");
    if (resultsLabel && showingSavedOnly) {
      resultsLabel.textContent = `${visibleCards} saved ${visibleCards === 1 ? "frame" : "frames"}`;
    }
  };

  const persistWishlist = () => {
    try {
      window.localStorage.setItem(wishlistKey, JSON.stringify(savedIds));
    } catch (error) {
      console.error("Could not save your frames list in this browser.", error);
    }
  };

  let wishlistSyncQueue = Promise.resolve();
  const syncCustomerWishlist = () => {
    const status =
      document.querySelector(".wishlist-sync-status") ||
      (() => {
        const element = document.createElement("p");
        element.className = "wishlist-sync-status";
        element.setAttribute("role", "status");
        element.setAttribute("aria-live", "polite");
        document.querySelector("main")?.append(element);
        return element;
      })();
    const productIds = savedIds.map(Number);
    wishlistSyncQueue = wishlistSyncQueue
      .catch(() => {})
      .then(async () => {
        const response = await fetch(document.body.dataset.wishlistUrl, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRF-Token": document.body.dataset.csrfToken,
          },
          body: JSON.stringify({ product_ids: productIds }),
        });
        if (!response.ok) {
          throw new Error(`Wishlist sync failed with HTTP ${response.status}.`);
        }
        status.textContent = "";
      })
      .catch((error) => {
        console.error("Could not sync saved frames to the account.", error);
        status.textContent =
          "Your saved frames could not sync. Please try again.";
      });
  };

  if (isCustomerAuthenticated) persistWishlist();

  document.querySelectorAll(".favorite-button").forEach((button) => {
    button.addEventListener("click", () => {
      const productId = button.dataset.productId;
      savedIds = savedIds.includes(productId)
        ? savedIds.filter((id) => id !== productId)
        : [...savedIds, productId];
      persistWishlist();
      refreshWishlist();
      if (isCustomerAuthenticated) syncCustomerWishlist();
    });
  });

  if (savedFilter) {
    savedFilter.addEventListener("click", () => {
      showingSavedOnly = !showingSavedOnly;
      refreshWishlist();
    });
  }
  document.querySelectorAll("form[data-customer-logout]").forEach((form) => {
    form.addEventListener("submit", () => {
      try {
        window.localStorage.removeItem(wishlistKey);
      } catch (error) {
        console.error("Could not clear the signed-in wishlist from this browser.", error);
      }
    });
  });
  refreshWishlist();
});
