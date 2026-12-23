
let currentPage = 1;


// ==========================================
// WEBSITE STATISTICS
// ==========================================

async function loadStats() {
    try {
        const response = await fetch("/api/stats");
        const data = await response.json();

        document.getElementById("totalListings").textContent =
            data.total_listings.toLocaleString("en-IN");

        document.getElementById("totalCities").textContent =
            data.cities;

        document.getElementById("averageRent").textContent =
            "₹" + data.average_rent.toLocaleString("en-IN");

    } catch (error) {
        console.error("Error loading statistics:", error);
    }
}


// ==========================================
// LOAD FILTER OPTIONS
// ==========================================

async function loadFilters() {
    try {
        const response = await fetch("/api/filters");
        const data = await response.json();

        const cityFilter = document.getElementById("cityFilter");
        const bhkFilter = document.getElementById("bhkFilter");
        const furnishingFilter = document.getElementById("furnishingFilter");

        data.cities.forEach(city => {
            cityFilter.add(new Option(city, city));
        });

        data.bhk.forEach(bhk => {
            bhkFilter.add(new Option(`${bhk} BHK`, bhk));
        });

        data.furnishing.forEach(furnishing => {
            furnishingFilter.add(new Option(furnishing, furnishing));
        });

    } catch (error) {
        console.error("Error loading filters:", error);
    }
}


// ==========================================
// LOAD LOCALITIES
// ==========================================

async function loadLocalities() {
    const city = document.getElementById("cityFilter").value;
    const localityFilter = document.getElementById("localityFilter");

    localityFilter.innerHTML =
        '<option value="">All localities</option>';

    try {
        const response = await fetch(
            `/api/localities?city=${encodeURIComponent(city)}`
        );

        const data = await response.json();

        data.localities.forEach(locality => {
            localityFilter.add(
                new Option(locality, locality)
            );
        });

    } catch (error) {
        console.error("Error loading localities:", error);
    }
}


// ==========================================
// PROPERTY CARD
// ==========================================

function createPropertyCard(property) {

    const card = document.createElement("div");
    card.className = "property-card";

    const content = document.createElement("div");
    content.className = "property-content";

    const tag = document.createElement("span");
    tag.className = "property-tag";
    tag.textContent = `${property.bhk} BHK`;

    const price = document.createElement("h3");
    price.className = "property-price";
    price.textContent =
        "₹" + Number(property.rent).toLocaleString("en-IN") + "/month";

    const locality = document.createElement("p");
    locality.className = "property-location";
    locality.textContent =
        `${property.locality}, ${property.city}`;

    const details = document.createElement("div");
    details.className = "property-details";
    details.textContent =
        `${property.size} sq.ft. · ${property.bathroom} Bathrooms`;

    const furnishing = document.createElement("p");
    furnishing.textContent = property.furnishing;

    content.append(tag, price, locality, details, furnishing);
    card.appendChild(content);

    return card;
}


// ==========================================
// PAGINATION
// ==========================================

function createPageButton(label, page, disabled = false) {

    const button = document.createElement("button");

    button.textContent = label;
    button.disabled = disabled;

    button.style.padding = "10px 18px";
    button.style.border = "1px solid #dce5dd";
    button.style.borderRadius = "8px";
    button.style.background = disabled ? "#eeeeee" : "#ffffff";
    button.style.color = "#234d3b";
    button.style.cursor = disabled ? "not-allowed" : "pointer";

    button.addEventListener("click", () => {
        loadProperties(page);
        window.scrollTo({
            top: document.getElementById("properties").offsetTop - 80,
            behavior: "smooth"
        });
    });

    return button;
}


function displayPagination(data) {

    const container =
        document.getElementById("paginationMessage");

    container.innerHTML = "";

    if (data.total_pages <= 1) {
        return;
    }

    const wrapper = document.createElement("div");

    wrapper.style.display = "flex";
    wrapper.style.justifyContent = "center";
    wrapper.style.alignItems = "center";
    wrapper.style.gap = "15px";
    wrapper.style.marginTop = "30px";

    const previousButton = createPageButton(
        "← Previous",
        data.page - 1,
        data.page === 1
    );

    const nextButton = createPageButton(
        "Next →",
        data.page + 1,
        data.page === data.total_pages
    );

    const pageText = document.createElement("span");

    pageText.textContent =
        `Page ${data.page} of ${data.total_pages}`;

    wrapper.append(previousButton, pageText, nextButton);
    container.appendChild(wrapper);
}


// ==========================================
// LOAD PROPERTIES
// ==========================================

async function loadProperties(page = 1) {

    currentPage = page;

    const city = document.getElementById("cityFilter").value;
    const locality = document.getElementById("localityFilter").value;
    const bhk = document.getElementById("bhkFilter").value;
    const furnishing = document.getElementById("furnishingFilter").value;
    const minRent = document.getElementById("minRent").value;
    const maxRent = document.getElementById("maxRent").value;

    const params = new URLSearchParams({
        city,
        locality,
        bhk,
        furnishing,
        min_rent: minRent,
        max_rent: maxRent,
        page
    });

    const propertyGrid =
        document.getElementById("propertyGrid");

    propertyGrid.innerHTML =
        '<div class="loading">Loading properties...</div>';

    try {

        const response = await fetch(
            `/api/properties?${params.toString()}`
        );

        const data = await response.json();

        propertyGrid.innerHTML = "";

        document.getElementById("resultCount").textContent =
            `${data.count.toLocaleString("en-IN")} properties found`;

        if (data.properties.length === 0) {

            propertyGrid.innerHTML =
                '<div class="loading">No properties found. Try changing your filters.</div>';

        } else {

            data.properties.forEach(property => {
                propertyGrid.appendChild(
                    createPropertyCard(property)
                );
            });

        }

        displayPagination(data);

    } catch (error) {

        console.error("Error loading properties:", error);

        propertyGrid.innerHTML =
            '<div class="loading">Unable to load properties. Please refresh.</div>';
    }
}


// ==========================================
// RENT PREDICTION - MACHINE LEARNING
// ==========================================

const predictionForm =
    document.getElementById("predictionForm");

predictionForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const predictButton =
        document.getElementById("predictButton");

    const predictedRent =
        document.getElementById("predictedRent");

    const predictionDescription =
        document.getElementById("predictionDescription");

    const predictionError =
        document.getElementById("predictionError");

    const predictionResult =
        document.getElementById("predictionResult");

    predictionError.textContent = "";

    // Collect property details
    const propertyData = {

        "BHK": Number(
            document.getElementById("predictBhk").value
        ),

        "Size": Number(
            document.getElementById("predictSize").value
        ),

        "Bathroom": Number(
            document.getElementById("predictBathroom").value
        ),

        "City":
            document.getElementById("predictCity").value,

        "Furnishing Status":
            document.getElementById("predictFurnishing").value,

        "Area Type":
            document.getElementById("predictAreaType").value,

        "Tenant Preferred":
            document.getElementById("predictTenant").value

    };


    // Validate size
    if (
        !Number.isFinite(propertyData.Size) ||
        propertyData.Size <= 0 ||
        propertyData.Size > 20000
    ) {

        predictionError.textContent =
            "Please enter a valid property size.";

        return;
    }


    // Show loading state
    predictButton.disabled = true;
    predictButton.textContent = "Predicting rent...";

    predictedRent.textContent = "Calculating...";
    predictionDescription.textContent =
        "Our Random Forest model is analysing your property details.";


    try {

        const response = await fetch("/api/predict", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(propertyData)

        });


        const data = await response.json();


        if (!response.ok || !data.success) {

            throw new Error(
                data.error || "Prediction failed."
            );

        }


        // Display predicted rent
        predictedRent.textContent =
            "₹" + data.predicted_rent.toLocaleString("en-IN");

        predictionDescription.textContent =
            "This is the estimated monthly rent based on the property details you provided.";


        // Highlight result
        predictionResult.scrollIntoView({
            behavior: "smooth",
            block: "nearest"
        });


    } catch (error) {

        console.error("Prediction error:", error);

        predictedRent.textContent = "₹ —";

        predictionDescription.textContent =
            "We couldn't generate your prediction.";

        predictionError.textContent = error.message;

    } finally {

        predictButton.disabled = false;

        predictButton.innerHTML =
            'Predict Monthly Rent <span>→</span>';

    }

});


// ==========================================
// SEARCH AND FILTER EVENTS
// ==========================================

document.getElementById("searchButton")
    .addEventListener("click", () => {
        loadProperties(1);
    });


document.getElementById("clearButton")
    .addEventListener("click", () => {

        document.getElementById("cityFilter").value = "";
        document.getElementById("bhkFilter").value = "";
        document.getElementById("furnishingFilter").value = "";
        document.getElementById("minRent").value = "";
        document.getElementById("maxRent").value = "";

        loadLocalities();
        loadProperties(1);

    });


document.getElementById("cityFilter")
    .addEventListener("change", async () => {

        await loadLocalities();
        loadProperties(1);

    });


// ==========================================
// INITIALIZE WEBSITE
// ==========================================

async function initializeWebsite() {

    await loadFilters();

    await loadLocalities();

    await loadStats();

    await loadProperties(1);

}

initializeWebsite();
