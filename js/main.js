// Load the shared header fragment into the placeholder container at the top of the page
async function loadSiteHeader() {
	const headerContainer = document.getElementById("site-header-container");

	// Stop safely if the page does not have a header placeholder
	if (!headerContainer) {
		return;
	}

	// Step up one folder if the current page is inside /blog/
	const isInBlogFolder = window.location.pathname.includes("/blog/");
	const headerPath = isInBlogFolder ? "../header.html" : "header.html";

	try {
		const response = await fetch(headerPath);

		if (!response.ok) {
			throw new Error(`Could not load ${headerPath} (status ${response.status})`);
		}

		const headerMarkup = await response.text();
		headerContainer.innerHTML = headerMarkup;
	} catch (error) {
		console.error("Error loading site header:", error);
	}
}

// Attach click and close behavior for the gallery lightbox when present on the page
function initGalleryLightbox() {
	const lightbox = document.querySelector(".gallery-lightbox");
	const lightboxImg = document.querySelector(".gallery-lightbox-img");
	const closeBtn = document.querySelector(".gallery-close");

	if (!lightbox || !lightboxImg || !closeBtn) {
		return;
	}

	document.querySelectorAll(".gallery-item").forEach((item) => {
		item.addEventListener("click", () => {
			lightboxImg.src = item.dataset.full || "";
			lightboxImg.alt = item.dataset.alt || "";
			lightbox.showModal();
		});
	});

	closeBtn.addEventListener("click", () => {
		lightbox.close();
	});

	lightbox.addEventListener("click", (event) => {
		if (event.target === lightbox) {
			lightbox.close();
		}
	});
}

// Run once the initial HTML document has been parsed
document.addEventListener("DOMContentLoaded", () => {
	loadSiteHeader();
	initGalleryLightbox();
});