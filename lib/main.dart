import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:google_fonts/google_fonts.dart';
import 'providers/patient_provider.dart';
import 'screens/role_selection_screen.dart';

// Existing cancer patient login screen
import 'screens/login_screen.dart';

// New role selector & general user screens

import 'screens/general_login_screen.dart';

void main() {
  runApp(
    MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => PatientProvider()),
      ],
      child: const OncoSenseApp(),
    ),
  );
}

class OncoSenseApp extends StatelessWidget {
  const OncoSenseApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'OncoSense & FitLife',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        primarySwatch: Colors.purple,
        primaryColor: const Color(0xFF667EEA),
        scaffoldBackgroundColor: Colors.white,
        textTheme: GoogleFonts.poppinsTextTheme(),
        appBarTheme: AppBarTheme(
          backgroundColor: const Color(0xFF667EEA),
          elevation: 0,
          titleTextStyle: GoogleFonts.poppins(
            fontSize: 20,
            fontWeight: FontWeight.w600,
            color: Colors.white,
          ),
        ),
      ),

      // 🏠 First screen that appears (choose role)
      home: const HomeSelectionScreen(),

      // 🔗 Define routes for quick navigation
      routes: {
        '/cancer_login': (_) => const LoginScreen(),
        '/general_login': (_) => const GeneralLoginScreen(),
      },
    );
  }
}
