import 'package:flutter/material.dart';
import 'login_screen.dart';

void main() {
  runApp(OncoSenseApp());
}

class OncoSenseApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'OncoSense',
      theme: ThemeData(primarySwatch: Colors.blue),
      debugShowCheckedModeBanner: false,
      home: LoginScreen(),
    );
  }
}
