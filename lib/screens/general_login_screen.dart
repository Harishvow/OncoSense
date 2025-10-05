import 'package:flutter/material.dart';
import '../../services/api_service.dart';
import 'general_dashboard.dart';

class GeneralLoginScreen extends StatefulWidget {
  const GeneralLoginScreen({super.key});

  @override
  State<GeneralLoginScreen> createState() => _GeneralLoginScreenState();
}

class _GeneralLoginScreenState extends State<GeneralLoginScreen> {
  final _formKey = GlobalKey<FormState>();
  final TextEditingController _name = TextEditingController();
  final TextEditingController _age = TextEditingController();
  final TextEditingController _gender = TextEditingController();
  final TextEditingController _contact = TextEditingController();
  bool _loading = false;

  void _register() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() => _loading = true);
    final result = await ApiService.registerGeneralUser(
      name: _name.text,
      age: int.parse(_age.text),
      gender: _gender.text,
      contact: _contact.text,
    );
    setState(() => _loading = false);

    if (result['success'] == true) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Registration successful!')),
      );
      Navigator.pushReplacement(
        context,
        MaterialPageRoute(builder: (_) => const GeneralDashboard()),
      );
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(result['message'] ?? 'Failed')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("General Patient Registration")),
      body: Padding(
        padding: const EdgeInsets.all(20),
        child: Form(
          key: _formKey,
          child: Column(
            children: [
              TextFormField(controller: _name, decoration: const InputDecoration(labelText: "Full Name"), validator: (v) => v!.isEmpty ? "Enter name" : null),
              TextFormField(controller: _age, decoration: const InputDecoration(labelText: "Age"), keyboardType: TextInputType.number, validator: (v) => v!.isEmpty ? "Enter age" : null),
              TextFormField(controller: _gender, decoration: const InputDecoration(labelText: "Gender")),
              TextFormField(controller: _contact, decoration: const InputDecoration(labelText: "Contact")),
              const SizedBox(height: 30),
              ElevatedButton(
                onPressed: _loading ? null : _register,
                style: ElevatedButton.styleFrom(backgroundColor: Colors.teal, padding: const EdgeInsets.symmetric(vertical: 14)),
                child: _loading ? const CircularProgressIndicator(color: Colors.white) : const Text("Register"),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
