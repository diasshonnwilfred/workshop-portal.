document.addEventListener("DOMContentLoaded", () => {
    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    function showError(input, message) {
        input.classList.add("input-invalid");
        let errorSpan = input.parentElement.querySelector(".js-error");
        if (!errorSpan) {
            errorSpan = document.createElement("span");
            errorSpan.className = "field-error js-error";
            input.parentElement.appendChild(errorSpan);
        }
        errorSpan.textContent = message;
    }

    function clearErrors(form) {
        form.querySelectorAll(".input-invalid").forEach((el) => {
            el.classList.remove("input-invalid");
        });
        form.querySelectorAll(".js-error").forEach((el) => el.remove());
    }

    // Validate Workshop & Proposal forms
    document.querySelectorAll('form[data-validate-workshop="true"]').forEach((form) => {
        form.addEventListener("submit", (event) => {
            clearErrors(form);
            let isValid = true;

            const title = form.querySelector('[name="title"]');
            const speakerName = form.querySelector('[name="speaker_name"]');
            const speakerEmail = form.querySelector('[name="speaker_email"]');
            const sessionDate = form.querySelector('[name="session_date"]');
            const venue = form.querySelector('[name="venue"]');
            const seatLimit = form.querySelector('[name="seat_limit"]');
            const description = form.querySelector('[name="description"]');

            if (title && title.value.trim().length < 3) {
                showError(title, "Workshop title is required (at least 3 characters).");
                isValid = false;
            }

            if (speakerName && speakerName.value.trim().length < 2) {
                showError(speakerName, "Speaker name is required.");
                isValid = false;
            }

            if (speakerEmail) {
                const emailVal = speakerEmail.value.trim();
                if (!emailVal || !emailPattern.test(emailVal)) {
                    showError(speakerEmail, "Please enter a valid speaker email address.");
                    isValid = false;
                }
            }

            if (sessionDate) {
                const dateVal = sessionDate.value;
                if (!dateVal) {
                    showError(sessionDate, "Session date is required.");
                    isValid = false;
                } else {
                    const today = new Date();
                    today.setHours(0, 0, 0, 0);
                    const chosen = new Date(dateVal + "T00:00:00");
                    if (chosen < today) {
                        showError(sessionDate, "Session date cannot be in the past.");
                        isValid = false;
                    }
                }
            }

            if (venue && !venue.value.trim()) {
                showError(venue, "Venue is required.");
                isValid = false;
            }

            if (seatLimit) {
                const seats = Number(seatLimit.value);
                if (!seatLimit.value || !Number.isInteger(seats) || seats <= 0) {
                    showError(seatLimit, "Seat capacity must be a positive whole number.");
                    isValid = false;
                }
            }

            if (description && description.value.trim().length < 15) {
                showError(description, "Description must be at least 15 characters.");
                isValid = false;
            }

            if (!isValid) {
                event.preventDefault();
            }
        });
    });

    // Validate Profile Photo upload form
    document.querySelectorAll('form[data-validate-photo="true"]').forEach((form) => {
        form.addEventListener("submit", (event) => {
            clearErrors(form);
            const fileInput = form.querySelector('input[type="file"]');
            if (!fileInput || !fileInput.files || fileInput.files.length === 0) {
                showError(fileInput, "Please choose an image file before uploading.");
                event.preventDefault();
                return;
            }

            const file = fileInput.files[0];
            const allowedExt = [".jpg", ".jpeg", ".png", ".webp"];
            const fileName = file.name.toLowerCase();
            const hasValidExt = allowedExt.some((ext) => fileName.endsWith(ext));

            if (!hasValidExt) {
                showError(fileInput, "Only JPG, JPEG, PNG, and WEBP images are allowed.");
                event.preventDefault();
                return;
            }

            const maxBytes = 2 * 1024 * 1024; // 2 MB
            if (file.size === 0) {
                showError(fileInput, "Uploaded file cannot be empty.");
                event.preventDefault();
            } else if (file.size > maxBytes) {
                showError(fileInput, "Image file size must not exceed 2 MB.");
                event.preventDefault();
            }
        });
    });
});
