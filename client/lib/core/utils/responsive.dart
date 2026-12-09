import 'package:flutter/widgets.dart';
import '../constants/app_constants.dart';

bool isDesktop(BuildContext context) =>
    MediaQuery.sizeOf(context).width >= AppConstants.desktopBreakpoint;
