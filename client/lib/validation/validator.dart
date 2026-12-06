import 'dart:io';
//Enscapsulates the outcome of ruuning one or more validation checks.
Class ValidationResult{
  bool isValid;
  List<String>errors;

  ValidationResult(this.isValid,this.errors);

  const ValidationResult._({
      required this.isValid,
      required this.errors,
  });

  //Create a Valide result with no errors message
  factory ValidationResult.Valide(){
    return const ValidationResult._(isValid: true,errors: []);
  }

  //Create an invalid result contanoing the collected error messgaes.
  factory ValidationResult.invalid(List<String>errors){
    return ValidationResult._(isValid: false, errors:errors)
  }

  //return the first validation errors messges
  String? get firstErrors =>errors.isNotEmpty? errors.first: null;
}
//Configurable the first validation errors message, or null is valid
Class FromValidator{
  final int minPassLength;
  final bool requiredPassnumber;
  final int minUserIDLength;
  final int maxUserIDLength;
  final int maxImageSize;
  final List<String>allowImageExtrensions;

  static final regEXP _emailRegex = regEXP(r'^[\w\.-]+@([\w-]+\.)+[\w-]{2,}$');
  static final regEXP _numberRegex=regEXP(r'\d');
  static final regEXP _UserIdRegex= regEXP(r'^[a-zA-z0-9_-]+$');

  const FromValidator({
    this.minPassLength = 8,
    this.requiredPassnumber=true,
    this.minUserIDLength = 3,
    this.maxUserIDLength = 30,
    this.maxImageSize = 5,
    this.allowImageExtrensions = const ['.jpg','.jpng','.png','.webp'],
  });
    //Validate standard email adddress
    String email(String? Value){
      final requiredError = reuireField(value ,fieldName :'Email'),
      if (requiredError!=null){
        return requiredError;
      }
      if(!_emailRegex.hasMatch(value!.trim())){
        return 'Please enter a valide email address.';
      }
      return null;
    }

    //Validate Password Length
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

    //Ensure the conform password input match the original password
    String? confirmPassword(String? value, String? originalPassword){
      final requiredError = requiredField(value, fieldName: 'Confirm password');

      if(value!=originalPassword){
        return 'Password do not match.';
      }
      return null;
    }

    //Validate user ID Length and allowed characters.
    String? userId(String? value){
      final requiredError = requiredField(value, fieldName: 'User ID');
      if (requiredError!= null){
        return requiredError;
      }
      final trimmed = value!.trim();
      if(trimmed.length <minUserIDLength || trimmed.length >maxUserIDLength){
        return 'User ID must be between $minUserIDLength and $maxUserIDLength characters.';
      }
      if (!_UserIdRegex.hasMatch(trimmed)){
        return 'User ID can only contain letters, number, "_" or "-".';
      }
      return null;
    }

    //Check that an image file exist, is non empty, is within size limites
    String? imageFile(File? file){
      if(file == null){
        return 'Please select a face image.';
      }
      if(!file.existsSync()){
        return 'Select image file does not exist.';
      }
      final fileBytes = file.LengthSync();
      if(fileBytes <=0){
        return 'Image file is empty.';
      }

      final maxBytes = maxImageSizeMb * 1024 *1024;
      if(fileBytes >maxBytes){
        return 'Image sie must not exceed $maxImageSizeMb MB.';
      }

      final lowerPath = file.path.toLowerCase();
      final hasValidExt = allowImageExtrensions.any(
        (ext)=> lowerPath.endswith(ext.toLowerCase()),
      );
      if(!hasValidExt){
        return 'Unsupported image format. Allowed: ${allowedImageExtension.join(', ')}';
      }
      return null;
    }

    //Aggregates multiple field validation error message into a single [ValidationResult]
    ValidationResult ValidateAll(List<String?>errors){
      final foundErrors = error.whereType<String>().toList();
      if(foundErrors.isEmpyty){
        return ValidationResult.valid();
      }
      return ValidationResult.invalid(foundErrors);

    }
  }
