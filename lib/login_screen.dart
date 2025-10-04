import 'package:flutter/material.dart';
import 'api_service.dart';
import 'profile_screen.dart';
import 'dashboard_screen.dart';

class LoginScreen extends StatefulWidget {
  @override
  _LoginScreenState createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final TextEditingController _patientIdController = TextEditingController();
  bool _loading = false;
  String? _error;

  Future<void> _login() async {
    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      // 🔹 Call API service
      final patient = await ApiService.login(_patientIdController.text);

      if (patient != null) {
        // ✅ If first-time login → go to ProfileScreen
        if (patient.age == 0 || patient.cancerType == "N/A") {
          Navigator.pushReplacement(
            context,
            MaterialPageRoute(
              builder: (_) => ProfileScreen(patientId: patient.patientId),
            ),
          );
        } else {
          // ✅ Otherwise → go to Dashboard
          Navigator.pushReplacement(
            context,
            MaterialPageRoute(
              builder: (_) => DashboardScreen(patientId: patient.patientId),
            ),
          );
        }
      } else {
        setState(() => _error = "Invalid Patient ID");
      }
    } catch (err) {
      setState(() => _error = err.toString());
    }

    setState(() => _loading = false);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text("Patient Login")),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            TextField(
              controller: _patientIdController,
              decoration: InputDecoration(labelText: "Enter Patient ID"),
            ),
            SizedBox(height: 20),
            _loading
                ? CircularProgressIndicator()
                : ElevatedButton(onPressed: _login, child: Text("Login")),
            if (_error != null) ...[
              SizedBox(height: 20),
              Text(_error!, style: TextStyle(color: Colors.red)),
            ]
          ],
        ),
      ),
    );
  }
}
