  "use client";
  import Link from "next/link";

  import { useState} from "react";
  import { useRouter } from "next/navigation";
  import { registerUser, signInWithGoogle } from "@/services/auth";
  import { toast } from "sonner";

  import { validateSignup } from "@/validations/signupValidation";
  import { getPasswordStrength } from "@/utils/passwordStrength";
  import ErrorMessage from "@/components/auth/ErrorMessage";

  import AuthLayout from "@/components/auth/AuthLayout";
  import AuthHeader from "@/components/auth/AuthHeader";
  import AuthInput from "@/components/auth/AuthInput";
  import PasswordInput from "@/components/auth/PasswordInput";
  import PrimaryButton from "@/components/auth/PrimaryButton";
  import Divider from "@/components/auth/Divider";
  import GoogleButton from "@/components/auth/GoogleButton";
  import AddressAutocomplete from "@/components/auth/AddressAutocomplete";

  export default function SignupPage() {
    
      const router = useRouter();

    const [firstName, setFirstName] = useState("");
    const [lastName, setLastName] = useState("");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [phoneNumber, setPhoneNumber] = useState("");
    const [address, setAddress] = useState("");
    const [addressPlaceId, setAddressPlaceId] = useState("");
    const [loading, setLoading] = useState(false);
    const [errors, setErrors] = useState({
      firstName: "",
      lastName: "",
      email: "",
      password: "",
      phoneNumber: "",
      address: "",
    });
    const passwordStrength = getPasswordStrength(password);
    // Derive button state from the latest field values, not from old error text.
    // This guarantees the button becomes usable as soon as the user fixes an error.
    const currentValidation = validateSignup(firstName, lastName, email, password, phoneNumber, address, addressPlaceId);
    const isFormValid = !currentValidation.firstName && !currentValidation.lastName && !currentValidation.email && !currentValidation.password && !currentValidation.phoneNumber && !currentValidation.address;
    const [touched, setTouched] = useState({
      firstName: false,
      lastName: false,
      email: false,
      password: false,
      phoneNumber: false,
      address: false,
    });

    function updateSignupField(field: "firstName" | "lastName" | "email" | "password" | "phoneNumber", value: string) {
      const nextFirstName = field === "firstName" ? value : firstName;
      const nextLastName = field === "lastName" ? value : lastName;
      const nextEmail = field === "email" ? value : email;
      const nextPassword = field === "password" ? value : password;
      const nextPhoneNumber = field === "phoneNumber" ? value : phoneNumber;
      if (field === "firstName") setFirstName(value);
      if (field === "lastName") setLastName(value);
      if (field === "email") setEmail(value);
      if (field === "password") setPassword(value);
      if (field === "phoneNumber") setPhoneNumber(value);
      setTouched((current) => ({ ...current, [field]: true }));
      setErrors(validateSignup(nextFirstName, nextLastName, nextEmail, nextPassword, nextPhoneNumber, address, addressPlaceId));
    }
    
    const handleSignup = async () => {

      const validationErrors = validateSignup(
    firstName,
    lastName,
    email,
    password,
    phoneNumber,
    address,
    addressPlaceId,
  );
  
    // Run Validation
    setErrors(validationErrors);
    setTouched({ firstName: true, lastName: true, email: true, password: true, phoneNumber: true, address: true });

    

    // Stop if there are any errors
    if (
      validationErrors.firstName ||
      validationErrors.lastName ||
      validationErrors.email ||
      validationErrors.password
      || validationErrors.phoneNumber
      || validationErrors.address
    ) {
      return;
    }

    setLoading(true);

    try {

      await registerUser(
        firstName,
        lastName,
        email,
        password,
        phoneNumber,
        address,
        addressPlaceId,
      );

      toast.success("Account created", { description: "A six-digit verification code was sent to your email." });

      setErrors({
        firstName: "",
        lastName: "",
        email: "",
        password: "",
        phoneNumber: "",
        address: "",
      });

      setTimeout(() => router.push(`/verify-email?email=${encodeURIComponent(email)}`), 700);

    }catch (error) {
    const message = error instanceof Error ? error.message : "Could not create account.";
    if (message.includes("already registered")) {
      setErrors({ firstName: "", lastName: "", email: message, password: "", phoneNumber: "", address: "" });
    }
    toast.error("Registration failed", { description: message });
    
  }
  finally {

        setLoading(false);

    }
  };

    return (
      <AuthLayout>
        <AuthHeader />

        <div className="rounded-2xl border border-black/15 bg-[#EAE6DB] p-5 shadow-lg shadow-black/5 sm:p-6">

          {/* Heading */}

          <h2 className="text-2xl font-bold tracking-tight text-[#181211]">
            Create your account
          </h2>

          <p className="mt-1 text-sm text-[#526174]">
            Get started free. No credit card required.
          </p>

          <div className="[&_.mt-4]:!mt-2 [&_.my-3]:!my-2 [&_.text-red-600]:text-xs">
            <div className="grid min-w-0 gap-x-4 sm:grid-cols-2">
              <div className="min-w-0">
                <AuthInput label="First name" type="text" placeholder="Jane" name="first-name" value={firstName} onChange={(event) => updateSignupField("firstName", event.target.value)} />
                <ErrorMessage message={touched.firstName ? errors.firstName : ""} />
              </div>
              <div className="min-w-0">
                <AuthInput label="Last name" type="text" placeholder="Doe" name="last-name" value={lastName} onChange={(event) => updateSignupField("lastName", event.target.value)} />
                <ErrorMessage message={touched.lastName ? errors.lastName : ""} />
              </div>
              <div className="min-w-0">
                <AuthInput label="Email" type="email" placeholder="you@example.com" name="email" value={email} onChange={(event) => updateSignupField("email", event.target.value)} />
                <ErrorMessage message={touched.email ? errors.email : ""} />
              </div>
              <div className="min-w-0">
                <AuthInput label="Phone number" type="tel" placeholder="+91 98765 43210" name="phone" value={phoneNumber} onChange={(event) => updateSignupField("phoneNumber", event.target.value)} />
                <ErrorMessage message={touched.phoneNumber ? errors.phoneNumber : ""} />
              </div>
            </div>
            <AddressAutocomplete
              value={address}
              placeId={addressPlaceId}
              error={touched.address ? errors.address : ""}
              onSelect={(suggestion) => {
                const nextAddress = suggestion?.formatted ?? "";
                const nextPlaceId = suggestion?.place_id ?? "";
                setAddress(nextAddress);
                setAddressPlaceId(nextPlaceId);
                setTouched((current) => ({ ...current, address: true }));
                setErrors(validateSignup(firstName, lastName, email, password, phoneNumber, nextAddress, nextPlaceId));
              }}
            />
            {/* Password */}
            <PasswordInput
              label="Password"
              placeholder="Create a strong password"
              name="password"
              value={password}
              onChange={(event) => updateSignupField("password", event.target.value)}
            />
            {(touched.password && errors.password || password) && (
              <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-0.5 text-xs">
                {touched.password && errors.password && <span className="text-red-600">{errors.password}</span>}
                {password && <span className={`font-medium ${passwordStrength === "Weak" ? "text-red-500" : passwordStrength === "Medium" ? "text-yellow-600" : "text-green-600"}`}>Strength: {passwordStrength}</span>}
              </div>
            )}
          </div>
          {/* Create Account Button */}

          <div className="mt-1.5">
            <PrimaryButton
                text={
                    loading
                        ? "Creating Account..."
                        : "Create Account"
                }
                type="button"
                onClick={handleSignup}
                disabled={loading || !isFormValid}
            />
          </div>

          {/* Divider */}

          <div>
            <Divider />
          </div>

          {/* Google Button */}

          <GoogleButton
            text="Sign up with Google"
            onClick={signInWithGoogle}
          />

          {/* Login Link */}

          <p className="mt-4 text-center text-sm text-[#526174]">
            Already have an account?{" "}
            <Link
              href="/login"
              className="font-semibold text-[#181211] hover:underline"
            >
              Log in
            </Link>
          </p>

        </div>

      </AuthLayout>
    );
  }
