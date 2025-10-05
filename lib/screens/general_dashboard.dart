import 'package:flutter/material.dart';
import '../../services/api_service.dart';

class GeneralDashboard extends StatefulWidget {
  const GeneralDashboard({super.key});

  @override
  State<GeneralDashboard> createState() => _GeneralDashboardState();
}

class _GeneralDashboardState extends State<GeneralDashboard> {
  final TextEditingController _sleep = TextEditingController();
  final TextEditingController _steps = TextEditingController();
  final TextEditingController _active = TextEditingController();
  final TextEditingController _calories = TextEditingController();
  final TextEditingController _water = TextEditingController();

  String _result = "";
  bool _isLoading = false;

  Future<void> _submit() async {
    // ✅ Prevent empty inputs
    if (_sleep.text.isEmpty ||
        _steps.text.isEmpty ||
        _active.text.isEmpty ||
        _calories.text.isEmpty ||
        _water.text.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text("⚠️ Please fill all fields.")),
      );
      return;
    }

    setState(() => _isLoading = true);

    try {
      final result = await ApiService.submitGeneralCheckin(
        patientId: 1, // replace this with dynamic patient id if available
        sleepHours: double.parse(_sleep.text),
        stepsCount: int.parse(_steps.text),
        activeMinutes: int.parse(_active.text),
        calories: double.parse(_calories.text),
        waterIntake: double.parse(_water.text),
      );

      setState(() {
        if (result['success'] == true) {
          _result =
              "🩺 Risk Level: ${result['predicted_health_risk']}\n"
              "📊 Risk Score: ${result['risk_score']}\n"
              "💡 Recommendation: ${result['recommendation']}";
        } else {
          _result = "❌ Failed to get AI feedback.";
        }
      });
    } catch (e) {
      setState(() {
        _result = "⚠️ Error submitting data: $e";
      });
    } finally {
      setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("🏥 General Health Dashboard")),
      body: Padding(
        padding: const EdgeInsets.all(20),
        child: SingleChildScrollView(
          child: Column(
            children: [
              _inputField("Sleep Hours", _sleep),
              _inputField("Steps Count", _steps),
              _inputField("Active Minutes", _active),
              _inputField("Calories Burned", _calories),
              _inputField("Water Intake (L)", _water),
              const SizedBox(height: 20),

              _isLoading
                  ? const CircularProgressIndicator(color: Colors.teal)
                  : ElevatedButton.icon(
                      onPressed: _submit,
                      icon: const Icon(Icons.analytics),
                      label: const Text("Submit Check-in"),
                    ),

              const SizedBox(height: 30),

              if (_result.isNotEmpty)
                Container(
                  padding: const EdgeInsets.all(16),
                  decoration: BoxDecoration(
                    color: Colors.teal.withOpacity(0.1),
                    borderRadius: BorderRadius.circular(10),
                    border: Border.all(color: Colors.teal, width: 1),
                  ),
                  child: Text(
                    _result,
                    style: const TextStyle(
                      fontSize: 16,
                      fontWeight: FontWeight.w600,
                      color: Colors.teal,
                    ),
                    textAlign: TextAlign.center,
                  ),
                ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _inputField(String label, TextEditingController controller) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: TextField(
        controller: controller,
        decoration: InputDecoration(
          labelText: label,
          border: const OutlineInputBorder(),
        ),
        keyboardType: TextInputType.number,
      ),
    );
  }
}
