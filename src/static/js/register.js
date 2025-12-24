function isValidPassword(password) {
    if (password.length < 10) {
        return false;
    }
    
    const hasUpperCase = /[A-Z]/.test(password);
    const hasLowerCase = /[a-z]/.test(password);
    const hasDigit = /\d/.test(password);
    
    return hasUpperCase && hasLowerCase && hasDigit;
}

function showError(message) {
    const statusDiv = document.getElementById("process-status");
    const statusText = document.getElementById("process-status-text");
    
    statusDiv.className = "process-status-error";
    statusDiv.style.display = "flex";
    statusText.textContent = message;
}

function hideError() {
    const statusDiv = document.getElementById("process-status");
    statusDiv.className = "process-status-hidden";
    statusDiv.style.display = "none";
}

function validateForm(event) {
    event.preventDefault();

    const fullname = document.getElementById("fullname_input").value.trim();
    const email = document.getElementById("email_input").value.trim();
    const username = document.getElementById("username_input").value.trim();
    const password = document.getElementById("password_input").value;
    const passwordAgain = document.getElementById("password_input_again").value;

    hideError();
    
    if (!fullname) {
        showError("Full name is required.");
        return false;
    }
    
    if (!email) {
        showError("Email address is required.");
        return false;
    }
    
    if (!username) {
        showError("Username is required.");
        return false;
    }
    
    if (!password) {
        showError("Password is required.");
        return false;
    }
    
    if (!passwordAgain) {
        showError("Please confirm your password.");
        return false;
    }

    if (password !== passwordAgain) {
        showError("Passwords do not match.");
        return false;
    }

    if (!isValidPassword(password)) {
        showError("Password must be at least 10 characters and include at least one uppercase letter, one lowercase letter, and one digit.");
        return false;
    }

    document.getElementById("registration-form").submit();
}

document.addEventListener("DOMContentLoaded", function() {
    const form = document.getElementById("registration-form");
    if (form) {
        form.addEventListener("submit", validateForm);
    }
});