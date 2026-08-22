document.addEventListener("DOMContentLoaded", function () {

    const resumeInput = document.getElementById("resume");
    const uploadArea = document.getElementById("uploadArea");
    const fileName = document.getElementById("fileName");

    const jobDescription = document.getElementById("jobDescription");
    const charCount = document.getElementById("charCount");

    const form = document.getElementById("analyzeForm");
    const button = document.getElementById("analyzeButton");


    // --------------------------------
    // RESUME FILE SELECTION
    // --------------------------------

    if (resumeInput) {

        resumeInput.addEventListener("change", function () {

            if (this.files && this.files.length > 0) {

                const file = this.files[0];

                // Show selected filename
                fileName.textContent = "✓ " + file.name;

                // Change upload area appearance
                uploadArea.classList.add("file-selected");

                // Change upload message
                const strongText =
                    uploadArea.querySelector("strong");

                const normalText =
                    uploadArea.querySelector("span:not(.file-name)");

                if (strongText) {
                    strongText.textContent = "Resume selected successfully";
                }

                if (normalText) {
                    normalText.textContent =
                        "Click here to choose a different file";
                }

            } else {

                fileName.textContent = "";

                uploadArea.classList.remove("file-selected");

            }

        });

    }


    // --------------------------------
    // JOB DESCRIPTION CHARACTER COUNT
    // --------------------------------

    if (jobDescription && charCount) {

        jobDescription.addEventListener("input", function () {

            charCount.textContent =
                this.value.length;

        });

    }


    // --------------------------------
    // FORM SUBMIT
    // --------------------------------

    if (form && button) {

        form.addEventListener("submit", function () {

            button.disabled = true;

            button.innerHTML = `
                <span>Analyzing Resume...</span>
                <span class="loading-spinner"></span>
            `;

        });

    }


    // --------------------------------
    // SCROLL TO RESULTS
    // --------------------------------

    const results =
        document.getElementById("results");

    if (results) {

        setTimeout(function () {

            results.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });

        }, 300);

    }

});