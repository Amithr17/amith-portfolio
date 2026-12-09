<?php
$submitted = ($_SERVER["REQUEST_METHOD"] === "POST");
$errors = [];
$data = [
  "full_name" => trim($_POST["full_name"] ?? ""),
  "email" => trim($_POST["email"] ?? ""),
  "phone" => trim($_POST["phone"] ?? ""),
  "dob" => trim($_POST["dob"] ?? ""),
  "gender" => trim($_POST["gender"] ?? ""),
  "course" => trim($_POST["course"] ?? ""),
  "address" => trim($_POST["address"] ?? ""),
  "comments" => trim($_POST["comments"] ?? "")
];
if ($submitted) {
  if ($data["full_name"] === "") $errors[] = "Full name is required.";
  if (!filter_var($data["email"], FILTER_VALIDATE_EMAIL)) $errors[] = "Enter a valid email address.";
  if (!preg_match('/^[0-9+\-\s]{7,15}$/', $data["phone"])) $errors[] = "Enter a valid phone number.";
  if ($data["dob"] === "") $errors[] = "Date of birth is required.";
  if (!in_array($data["gender"], ["Male", "Female", "Other"], true)) $errors[] = "Select a valid gender.";
  if ($data["course"] === "") $errors[] = "Please select a course.";
  if ($data["address"] === "") $errors[] = "Address is required.";
}
function h($value) { return htmlspecialchars((string)$value, ENT_QUOTES, "UTF-8"); }
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Online Registration Application</title>
  <link rel="stylesheet" href="style.css">
  <script src="https://code.jquery.com/jquery-3.7.1.min.js"></script>
</head>
<body>
<header class="topbar"><div class="brand">ONLINE <span>REGISTRATION</span></div><p>Application Form</p></header>
<main class="container">
<?php if ($submitted && !$errors): ?>
  <section class="success-card">
    <div class="success-icon">✓</div><p class="eyebrow">SUBMISSION SUCCESSFUL</p>
    <h1>Registration Details</h1><p class="subtitle">Your information has been received successfully.</p>
    <div class="details-grid">
      <div><span>Full Name</span><strong><?= h($data["full_name"]) ?></strong></div>
      <div><span>Email Address</span><strong><?= h($data["email"]) ?></strong></div>
      <div><span>Phone Number</span><strong><?= h($data["phone"]) ?></strong></div>
      <div><span>Date of Birth</span><strong><?= h($data["dob"]) ?></strong></div>
      <div><span>Gender</span><strong><?= h($data["gender"]) ?></strong></div>
      <div><span>Course Applied For</span><strong><?= h($data["course"]) ?></strong></div>
      <div class="full"><span>Address</span><strong><?= nl2br(h($data["address"])) ?></strong></div>
      <div class="full"><span>Additional Information</span><strong><?= $data["comments"] !== "" ? nl2br(h($data["comments"])) : "Not provided" ?></strong></div>
    </div>
    <button class="btn" onclick="window.print()">Print Details</button>
    <a class="text-link" href="index.php">Submit another application</a>
  </section>
<?php else: ?>
  <section class="form-card">
    <div class="form-heading"><p class="eyebrow">WELCOME</p><h1>Application Form</h1><p class="subtitle">Please complete the details below to register.</p></div>
    <?php if ($errors): ?><div class="error-box"><strong>Please correct the following:</strong><ul><?php foreach ($errors as $error): ?><li><?= h($error) ?></li><?php endforeach; ?></ul></div><?php endif; ?>
    <form id="registrationForm" method="POST" action="index.php" novalidate>
      <div class="form-grid">
        <label>Full Name <span>*</span><input type="text" name="full_name" placeholder="Enter your full name" value="<?= h($data["full_name"]) ?>" required></label>
        <label>Email Address <span>*</span><input type="email" name="email" placeholder="example@email.com" value="<?= h($data["email"]) ?>" required></label>
        <label>Phone Number <span>*</span><input type="tel" name="phone" placeholder="Enter phone number" value="<?= h($data["phone"]) ?>" required></label>
        <label>Date of Birth <span>*</span><input type="date" name="dob" value="<?= h($data["dob"]) ?>" required></label>
        <label>Gender <span>*</span><select name="gender" required><option value="">Select gender</option><?php foreach (["Male","Female","Other"] as $g): ?><option value="<?= h($g) ?>" <?= $data["gender"] === $g ? "selected" : "" ?>><?= h($g) ?></option><?php endforeach; ?></select></label>
        <label>Course Applied For <span>*</span><select name="course" required><option value="">Select course</option><?php foreach (["Computer Science Engineering","Information Science Engineering","Electronics and Communication","Mechanical Engineering","Civil Engineering","Other"] as $c): ?><option value="<?= h($c) ?>" <?= $data["course"] === $c ? "selected" : "" ?>><?= h($c) ?></option><?php endforeach; ?></select></label>
        <label class="full">Address <span>*</span><textarea name="address" rows="3" placeholder="Enter your full address" required><?= h($data["address"]) ?></textarea></label>
        <label class="full">Additional Information <small>(Optional)</small><textarea name="comments" rows="3" placeholder="Any additional information"><?= h($data["comments"]) ?></textarea></label>
      </div>
      <label class="agree"><input type="checkbox" id="agree" required> I confirm that the information provided is accurate.</label>
      <p class="client-error" id="clientError" aria-live="polite"></p>
      <button class="btn submit-btn" type="submit">Submit Application <span>→</span></button>
      <p class="required-note">Fields marked * are mandatory.</p>
    </form>
  </section>
<?php endif; ?>
</main>
<footer>Online Registration Application · HTML · CSS · JavaScript · jQuery · PHP</footer>
<script src="script.js"></script>
</body></html>