// validations/signupValidation.ts

export interface SignupErrors {
  firstName: string;
  lastName: string;
  email: string;
  password: string;
  phoneNumber: string;
  address: string;
}

export function validateSignup(
  firstName: string,
  lastName: string,
  email: string,
  password: string,
  phoneNumber: string,
  address: string,
  addressPlaceId: string,
): SignupErrors {

  const errors: SignupErrors = {
  firstName: "",
  lastName: "",
  email: "",
  password: "",
  phoneNumber: "",
  address: "",
};

  // ==========================
  // First and last name validation
  // ==========================

  const validateNamePart = (value: string, label: string) => {
    const trimmed = value.trim();
    if (!trimmed) return `${label} is required.`;
    if (trimmed.length < 2) return `${label} must be at least 2 characters.`;
    if (trimmed.length > 50) return `${label} cannot exceed 50 characters.`;
    if (!/^[A-Za-z]+(?:[ '-][A-Za-z]+)*$/.test(trimmed)) return `${label} can contain only letters, spaces, apostrophes, and hyphens.`;
    return "";
  };
  errors.firstName = validateNamePart(firstName, "First name");
  errors.lastName = validateNamePart(lastName, "Last name");

  // ==========================
  // Email Validation
  // ==========================

  const trimmedEmail = email.trim().toLowerCase();

if (!trimmedEmail) {

  errors.email = "Email is required.";

}
else if (trimmedEmail.includes(" ")) {

  errors.email = "Email cannot contain spaces.";

}
else if (trimmedEmail.length > 254) {

  errors.email = "Email cannot exceed 254 characters.";

}
else if (
  !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmedEmail)
) {

  errors.email = "Enter a valid email address.";

}

  // ==========================
  // Phone number validation
  // ==========================
  const normalisedPhone = phoneNumber.replace(/[\s().-]/g, "");
  if (!normalisedPhone) {
    errors.phoneNumber = "Phone number is required.";
  } else if (!/^\+?[1-9]\d{7,14}$/.test(normalisedPhone)) {
    errors.phoneNumber = "Enter a valid phone number with 8 to 15 digits.";
  }

  // ==========================
  // Address validation
  // ==========================
  if (!address.trim() || !addressPlaceId.trim()) {
    errors.address = "Choose an address from the suggestions.";
  }

  // ==========================
// Password Validation
// ==========================

const trimmedPassword = password.trim();

if (!trimmedPassword) {

  errors.password = "Password is required.";

}
else if (password !== trimmedPassword) {

  errors.password =
    "Password cannot start or end with spaces.";

}
else if (trimmedPassword.length < 8) {

  errors.password =
    "Password must be at least 8 characters.";

}
else if (trimmedPassword.length > 128) {

  errors.password =
    "Password cannot exceed 128 characters.";

}
else if (!/[A-Z]/.test(trimmedPassword)) {

  errors.password =
    "Password must contain at least one uppercase letter.";

}
else if (!/[a-z]/.test(trimmedPassword)) {

  errors.password =
    "Password must contain at least one lowercase letter.";

}
else if (!/[0-9]/.test(trimmedPassword)) {

  errors.password =
    "Password must contain at least one number.";

}
else if (!/[!@#$%^&*(),.?":{}|<>]/.test(trimmedPassword)) {

  errors.password =
    "Password must contain at least one special character.";

}

  return errors;
}
