import 'package:flutter/material.dart';
import 'package:file_picker/file_picker.dart';
import 'api_service.dart';
import 'dashboard_screen.dart';

class ProfileScreen extends StatefulWidget {
  final String patientId;
  ProfileScreen({required this.patientId});

  @override
  _ProfileScreenState createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  final _formKey = GlobalKey<FormState>();
  final Map<String, String> _formData = {};
  PlatformFile? _selectedFile; // for uploaded file

  // Pick file function
  Future<void> _pickFile() async {
    FilePickerResult? result = await FilePicker.platform.pickFiles(
      type: FileType.custom,
      allowedExtensions: ['pdf', 'jpg', 'jpeg', 'png'],
    );

    if (result != null) {
      setState(() {
        _selectedFile = result.files.first;
      });
    }
  }

  // Save profile
  Future<void> _saveProfile() async {
    try {
      final result = await ApiService.saveProfile(
        widget.patientId,
        _formData,
        filePath: _selectedFile?.path,   // pass file if selected
        fileName: _selectedFile?.name,
      );

      if (result['success']) {
        Navigator.pushReplacement(
          context,
          MaterialPageRoute(
            builder: (_) => DashboardScreen(patientId: widget.patientId),
          ),
        );
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text("❌ ${result['message']}")),
        );
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text("Error saving profile: $e")),
      );
    }
  }

  // TextField builder
  Widget _buildTextField(String label, String field) {
    return TextFormField(
      decoration: InputDecoration(labelText: label),
      onSaved: (value) => _formData[field] = value ?? "",
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text("Complete Profile")),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Form(
          key: _formKey,
          child: ListView(
            children: [
              _buildTextField("Previous Surgeries", "previous_surgeries"),
              _buildTextField("Other Conditions", "other_conditions"),
              _buildTextField("Current Medications", "current_medications"),
              _buildTextField("Allergies", "allergies"),
              _buildTextField("Family Cancer History", "family_cancer_history"),
              _buildTextField("Smoking", "smoking"),
              _buildTextField("Alcohol", "alcohol"),
              _buildTextField("Exercise", "exercise"),
              _buildTextField("Diet", "diet"),
              _buildTextField("Sleep Quality", "sleep_quality"),
              SizedBox(height: 20),

              // Upload Button
              ElevatedButton(
                onPressed: _pickFile,
                child: Text(
                  _selectedFile == null
                      ? "Upload Old Medical Record"
                      : "File Selected: ${_selectedFile!.name}",
                ),
              ),
              SizedBox(height: 20),

              // Save Button
              ElevatedButton(
                onPressed: () {
                  _formKey.currentState?.save();
                  _saveProfile();
                },
                child: Text("Save Profile"),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
