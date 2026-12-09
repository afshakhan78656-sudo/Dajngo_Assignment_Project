// StayFinder - Simple JavaScript interactions

document.addEventListener("DOMContentLoaded", function () {
    // Mobile navbar toggle
    const toggleBtn = document.getElementById("menuToggle");
    const navWrapper = document.getElementById("navMenuWrapper");

    if (toggleBtn && navWrapper) {
        toggleBtn.addEventListener("click", function () {
            navWrapper.classList.toggle("open");
        });
    }

    // Browser geolocation button for Nearby PGs page
    const locateBtn = document.getElementById("useMyLocationBtn");
    const latInput = document.getElementById("latInput");
    const lngInput = document.getElementById("lngInput");
    const geoStatus = document.getElementById("geoStatus");

    if (locateBtn && latInput && lngInput) {
        locateBtn.addEventListener("click", function () {
            if (!navigator.geolocation) {
                if (geoStatus) {
                    geoStatus.textContent = "Geolocation is not supported by your browser.";
                }
                return;
            }
            if (geoStatus) {
                geoStatus.textContent = "Detecting your location...";
            }
            navigator.geolocation.getCurrentPosition(
                function (position) {
                    latInput.value = position.coords.latitude.toFixed(4);
                    lngInput.value = position.coords.longitude.toFixed(4);
                    if (geoStatus) {
                        geoStatus.textContent = "Location detected! Click Search Nearby PGs.";
                    }
                },
                function () {
                    if (geoStatus) {
                        geoStatus.textContent = "Could not detect location. Please pick an Ahmedabad area preset below.";
                    }
                }
            );
        });
    }
});

// Fill coordinates from Ahmedabad area preset buttons
function selectAreaPreset(lat, lng) {
    const latInput = document.getElementById("latInput");
    const lngInput = document.getElementById("lngInput");
    const form = document.getElementById("nearbySearchForm");
    if (latInput && lngInput) {
        latInput.value = lat;
        lngInput.value = lng;
    }
    if (form) {
        form.submit();
    }
}
