import 'dart:io';

/// Encapsulates the outcome of running one or more validation checks.
class ValidationResult {
  final bool isValid;
  final List<String> errors;

  const ValidationResult._({
    required this.isValid,
    required this.errors,
  });

  /// Creates a valid result with no error messages.
  factory ValidationResult.valid() {
    return const ValidationResult._(isValid: true, errors: []);
  }

  /// Creates an invalid result containing the collected error messages.
  factory ValidationResult.invalid(List<String> errors) {
    return ValidationResult._(isValid: false, errors: errors);
  }

  /// Returns the first validation error message, if any.
  String? get firstError => errors.isNotEmpty ? errors.first : null;
}

/// Configurable form and file validator for the client application.
class FormValidator {
  final int minPasswordLength;
  final bool requirePasswordNumber;
  final int minUserIdLength;
  final int maxUserIdLength;
  final int maxImageSizeMb;
  final List<String> allowedImageExtensions;

  static final RegExp _emailRegex = RegExp(r'^[\w\.-]+@([\w-]+\.)+[\w-]{2,}$');
  static final RegExp _numberRegex = RegExp(r'\d');
  static final RegExp _userIdRegex = RegExp(r'^[a-zA-Z0-9_-]+$');

  const FormValidator({
    this.minPasswordLength = 8,
    this.requirePasswordNumber = true,
    this.minUserIdLength = 3,
    this.maxUserIdLength = 30,
    this.maxImageSizeMb = 5,
    this.allowedImageExtensions = const ['.jpg', '.jpeg', '.png', '.webp'],
  });

  /// Validates that a required text field is not null or blank.
  String? requiredField(String? value, {String fieldName = 'Field'}) {
    if (value == null || value.trim().isEmpty) {
      return '$fieldName is required.';
    }
    return null;
  }

  /// Validates a standard email address.
  String? email(String? value) {
    final requiredError = requiredField(value, fieldName: 'Email');
    if (requiredError != null) {
      return requiredError;
    }
    if (!_emailRegex.hasMatch(value!.trim())) {
      return 'Please enter a valid email address.';
    }
    return null;
  }

  /// Validates password length and optional numeric requirement.
  String? password(String? value) {
    final requiredError = requiredField(value, fieldName: 'Password');
    if (requiredError != null) return requiredError;

    final pwd = value!;
    if (pwd.length < minPasswordLength) {
      return 'Password must be at least $minPasswordLength characters.';
    }
    if (requirePasswordNumber && !_numberRegex.hasMatch(pwd)) {
      return 'Password must include at least one number.';
    }
    return null;
  }

  /// Ensures the confirmation password matches the original password.
  String? confirmPassword(String? value, String? originalPassword) {
    final requiredError = requiredField(value, fieldName: 'Confirm password');
    if (requiredError != null) return requiredError;

    if (value != originalPassword) {
      return 'Passwords do not match.';
    }
    return null;
  }

  /// Validates user ID length and allowed characters.
  String? userId(String? value) {
    final requiredError = requiredField(value, fieldName: 'User ID');
    if (requiredError != null) {
      return requiredError;
    }
    final trimmed = value!.trim();
    if (trimmed.length < minUserIdLength || trimmed.length > maxUserIdLength) {
      return 'User ID must be between $minUserIdLength and $maxUserIdLength characters.';
    }
    if (!_userIdRegex.hasMatch(trimmed)) {
      return 'User ID can only contain letters, numbers, "_" or "-".';
    }
    return null;
  }

  /// Checks that an image file exists, is non-empty, and meets size/extension rules.
  String? imageFile(File? file) {
    if (file == null) {
      return 'Please select a face image.';
    }
    if (!file.existsSync()) {
      return 'Selected image file does not exist.';
    }
    final fileBytes = file.lengthSync();
    if (fileBytes <= 0) {
      return 'Image file is empty.';
    }

    final maxBytes = maxImageSizeMb * 1024 * 1024;
    if (fileBytes > maxBytes) {
      return 'Image size must not exceed $maxImageSizeMb MB.';
    }

    final lowerPath = file.path.toLowerCase();
    final hasValidExt = allowedImageExtensions.any(
      (ext) => lowerPath.endsWith(ext.toLowerCase()),
    );
    if (!hasValidExt) {
      return 'Unsupported image format. Allowed: ${allowedImageExtensions.join(', ')}';
    }
    return null;
  }

  /// Aggregates multiple field validation error messages into a single [ValidationResult].
  ValidationResult validateAll(List<String?> errors) {
    final foundErrors = errors.whereType<String>().toList();
    if (foundErrors.isEmpty) {
      return ValidationResult.valid();
    }
    return ValidationResult.invalid(foundErrors);
  }
}