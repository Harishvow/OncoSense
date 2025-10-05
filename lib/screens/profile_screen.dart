// lib/screens/profile_screen.dart

import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/patient_provider.dart';
import '../services/api_service.dart';

class ProfileScreen extends StatefulWidget {
  const ProfileScreen({super.key});

  @override
  State<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  final _formKey = GlobalKey<FormState>();
  bool _isEditing = false;
  bool _isSaving = false;

  // Form controllers
  final _previousSurgeriesController = TextEditingController();
  final _otherConditionsController = TextEditingController();
  final _currentMedicationsController = TextEditingController();
  final _allergiesController = TextEditingController();
  final _familyHistoryController = TextEditingController();

  String _smoking = 'No';
  String _alcohol = 'No';
  String _exercise = 'Regular';
  String _diet = 'Balanced';
  String _sleepQuality = 'Good';

  Future<void> _saveProfile() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() => _isSaving = true);

    final provider = Provider.of<PatientProvider>(context, listen: false);
    final patientId = provider.currentPatient?.patientId ?? '';

    final profileData = {
      'previous_surgeries': _previousSurgeriesController.text,
      'other_conditions': _otherConditionsController.text,
      'current_medications': _currentMedicationsController.text,
      'allergies': _allergiesController.text,
      'family_cancer_history': _familyHistoryController.text,
      'smoking': _smoking,
      'alcohol': _alcohol,
      'exercise': _exercise,
      'diet': _diet,
      'sleep_quality': _sleepQuality,
    };

    final result = await ApiService.saveProfile(
      patientId: patientId,
      profileData: profileData,
    );

    setState(() => _isSaving = false);

    if (mounted) {
      if (result['success'] == true) {
        setState(() => _isEditing = false);
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Profile saved successfully!'),
            backgroundColor: Colors.green,
          ),
        );
        // Refresh dashboard
        provider.loadDashboard();
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(result['message'] ?? 'Failed to save profile'),  // ← FIXED LINE
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final patient = Provider.of<PatientProvider>(context).currentPatient;

    return Scaffold(
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Form(
          key: _formKey,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Header Card
              Card(
                elevation: 4,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(16),
                ),
                child: Container(
                  padding: const EdgeInsets.all(16),
                  decoration: BoxDecoration(
                    gradient: const LinearGradient(
                      colors: [Color(0xFF667EEA), Color(0xFF764BA2)],
                    ),
                    borderRadius: BorderRadius.circular(16),
                  ),
                  child: Row(
                    children: [
                      CircleAvatar(
                        radius: 40,
                        backgroundColor: Colors.white,
                        child: Text(
                          patient?.name[0].toUpperCase() ?? 'P',
                          style: const TextStyle(
                            fontSize: 32,
                            fontWeight: FontWeight.bold,
                            color: Color(0xFF667EEA),
                          ),
                        ),
                      ),
                      const SizedBox(width: 16),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              patient?.name ?? 'Patient',
                              style: const TextStyle(
                                color: Colors.white,
                                fontSize: 22,
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                            Text(
                              'ID: ${patient?.patientId ?? ""}',
                              style: const TextStyle(color: Colors.white70),
                            ),
                            Text(
                              '${patient?.age ?? 0} years, ${patient?.gender ?? ""}',
                              style: const TextStyle(color: Colors.white70),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 24),

              // Edit Button
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  const Text(
                    'Health Profile',
                    style: TextStyle(
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  ElevatedButton.icon(
                    onPressed: () {
                      setState(() => _isEditing = !_isEditing);
                    },
                    icon: Icon(_isEditing ? Icons.close : Icons.edit, color: Colors.white),
                    label: Text(
                      _isEditing ? 'Cancel' : 'Edit',
                      style: const TextStyle(color: Colors.white),
                    ),
                    style: ElevatedButton.styleFrom(
                      backgroundColor: _isEditing ? Colors.grey : const Color(0xFF667EEA),
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 16),

              // Medical History Section
              _buildSectionTitle('Medical History'),
              _buildTextField(
                controller: _previousSurgeriesController,
                label: 'Previous Surgeries',
                hint: 'List any previous surgeries',
                enabled: _isEditing,
              ),
              _buildTextField(
                controller: _otherConditionsController,
                label: 'Other Health Conditions',
                hint: 'Diabetes, hypertension, etc.',
                enabled: _isEditing,
              ),
              _buildTextField(
                controller: _currentMedicationsController,
                label: 'Current Medications',
                hint: 'List all current medications',
                enabled: _isEditing,
              ),
              _buildTextField(
                controller: _allergiesController,
                label: 'Allergies',
                hint: 'Food, drug allergies, etc.',
                enabled: _isEditing,
              ),
              _buildTextField(
                controller: _familyHistoryController,
                label: 'Family Cancer History',
                hint: 'Any family history of cancer',
                enabled: _isEditing,
              ),

              const SizedBox(height: 24),

              // Lifestyle Section
              _buildSectionTitle('Lifestyle Factors'),
              _buildDropdownField(
                label: 'Smoking',
                value: _smoking,
                items: ['No', 'Yes', 'Former Smoker'],
                enabled: _isEditing,
                onChanged: (value) => setState(() => _smoking = value!),
              ),
              _buildDropdownField(
                label: 'Alcohol Consumption',
                value: _alcohol,
                items: ['No', 'Occasional', 'Regular'],
                enabled: _isEditing,
                onChanged: (value) => setState(() => _alcohol = value!),
              ),
              _buildDropdownField(
                label: 'Exercise Frequency',
                value: _exercise,
                items: ['Never', 'Occasional', 'Regular', 'Daily'],
                enabled: _isEditing,
                onChanged: (value) => setState(() => _exercise = value!),
              ),
              _buildDropdownField(
                label: 'Diet Pattern',
                value: _diet,
                items: ['Balanced', 'Vegetarian', 'Non-Vegetarian', 'Vegan'],
                enabled: _isEditing,
                onChanged: (value) => setState(() => _diet = value!),
              ),
              _buildDropdownField(
                label: 'Sleep Quality',
                value: _sleepQuality,
                items: ['Good', 'Fair', 'Poor'],
                enabled: _isEditing,
                onChanged: (value) => setState(() => _sleepQuality = value!),
              ),

              const SizedBox(height: 32),

              // Save Button
              if (_isEditing)
                SizedBox(
                  width: double.infinity,
                  height: 56,
                  child: ElevatedButton(
                    onPressed: _isSaving ? null : _saveProfile,
                    style: ElevatedButton.styleFrom(
                      backgroundColor: const Color(0xFF667EEA),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(12),
                      ),
                    ),
                    child: _isSaving
                        ? const CircularProgressIndicator(color: Colors.white)
                        : const Text(
                            'Save Profile',
                            style: TextStyle(
                              fontSize: 18,
                              fontWeight: FontWeight.bold,
                              color: Colors.white,
                            ),
                          ),
                  ),
                ),

              const SizedBox(height: 16),

              // Cancer Information Card
              Card(
                elevation: 4,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(16),
                ),
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text(
                        'Cancer Information',
                        style: TextStyle(
                          fontSize: 18,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                      const Divider(height: 24),
                      _buildInfoRow('Cancer Type', patient?.cancerType ?? 'N/A'),
                      _buildInfoRow('Stage', patient?.cancerStage ?? 'N/A'),
                      _buildInfoRow('Speciality', patient?.speciality ?? 'N/A'),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildSectionTitle(String title) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12, top: 8),
      child: Text(
        title,
        style: const TextStyle(
          fontSize: 18,
          fontWeight: FontWeight.bold,
          color: Color(0xFF667EEA),
        ),
      ),
    );
  }

  Widget _buildTextField({
    required TextEditingController controller,
    required String label,
    required String hint,
    required bool enabled,
  }) {
    return Card(
      elevation: 2,
      margin: const EdgeInsets.only(bottom: 12),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: TextFormField(
          controller: controller,
          enabled: enabled,
          maxLines: 2,
          decoration: InputDecoration(
            labelText: label,
            hintText: hint,
            border: InputBorder.none,
            labelStyle: const TextStyle(fontWeight: FontWeight.w600),
          ),
        ),
      ),
    );
  }

  Widget _buildDropdownField({
    required String label,
    required String value,
    required List<String> items,
    required bool enabled,
    required ValueChanged<String?> onChanged,
  }) {
    return Card(
      elevation: 2,
      margin: const EdgeInsets.only(bottom: 12),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              label,
              style: const TextStyle(fontWeight: FontWeight.w600),
            ),
            const SizedBox(height: 8),
            DropdownButtonFormField<String>(
              value: value,
              decoration: InputDecoration(
                border: OutlineInputBorder(borderRadius: BorderRadius.circular(8)),
                contentPadding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                enabled: enabled,
              ),
              items: items.map((item) {
                return DropdownMenuItem(value: item, child: Text(item));
              }).toList(),
              onChanged: enabled ? onChanged : null,
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildInfoRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(
            label,
            style: const TextStyle(
              fontWeight: FontWeight.w600,
              color: Colors.grey,
            ),
          ),
          Text(
            value,
            style: const TextStyle(
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }

  @override
  void dispose() {
    _previousSurgeriesController.dispose();
    _otherConditionsController.dispose();
    _currentMedicationsController.dispose();
    _allergiesController.dispose();
    _familyHistoryController.dispose();
    super.dispose();
  }
}