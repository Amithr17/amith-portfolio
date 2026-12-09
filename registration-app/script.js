$(function () {
  $("#registrationForm").on("submit", function (event) {
    const form = this;
    const email = $('input[name="email"]').val().trim();
    const phone = $('input[name="phone"]').val().trim();
    let message = "";
    if (!form.checkValidity()) message = "Please complete all required fields correctly.";
    else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) message = "Please enter a valid email address.";
    else if (!/^[0-9+\-\s]{7,15}$/.test(phone)) message = "Please enter a valid phone number.";
    else if (!$("#agree").is(":checked")) message = "Please confirm that the information is accurate.";
    if (message) { event.preventDefault(); $("#clientError").text(message); }
    else { $("#clientError").text(""); }
  });
  $("input, select, textarea").on("input change", function () { $("#clientError").text(""); });
});