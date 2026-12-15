
document.addEventListener("DOMContentLoaded", function () {

    const form = document.getElementById("farmerForm");
    const progressBar = document.getElementById("progressBar");
    const progressText = document.getElementById("progressText");
    const submitBtn = document.getElementById("submitBtn");

    const requiredFields = Array.from(
        form.querySelectorAll("[required]")
    );

    function updateProgress() {

        let completed = 0;

        requiredFields.forEach(function (field) {

            if (field.value.trim() !== "") {
                completed++;
            }

        });

        const percentage = Math.round(
            (completed / requiredFields.length) * 100
        );

        progressBar.style.width = percentage + "%";
        progressText.textContent = percentage + "%";
    }

    form.addEventListener("input", updateProgress);
    form.addEventListener("change", updateProgress);

    // PIN code validation

    const pincode = form.querySelector('[name="pincode"]');

    pincode.addEventListener("input", function () {
        this.value = this.value.replace(/\D/g, "").slice(0, 6);
    });

    // Validate the form before submission

    form.addEventListener("submit", function (event) {

        const pin = pincode.value.trim();

        if (!/^\d{6}$/.test(pin)) {
            event.preventDefault();
            alert("Please enter a valid 6-digit PIN code.");
            pincode.focus();
            return;
        }

        const landArea = Number(
            form.querySelector('[name="land_area"]').value
        );

        if (!Number.isFinite(landArea) || landArea <= 0) {
            event.preventDefault();
            alert("Please enter a valid land area.");
            return;
        }

        const familyIncome = Number(
            form.querySelector('[name="family_income"]').value
        );

        if (!Number.isFinite(familyIncome) || familyIncome < 0) {
            event.preventDefault();
            alert("Please enter a valid family income.");
            return;
        }

        submitBtn.disabled = true;
        submitBtn.textContent = "Checking Details...";

    });

    updateProgress();

});