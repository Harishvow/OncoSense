import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/patient_provider.dart';
import '../services/api_service.dart';

class SymptomEntryScreen extends StatefulWidget {
  const SymptomEntryScreen({super.key});

  @override
  State<SymptomEntryScreen> createState() => _SymptomEntryScreenState();
}

class _SymptomEntryScreenState extends State<SymptomEntryScreen> {
  final _formKey = GlobalKey<FormState>();
  
  int _moodScore = 5;
  String _exerciseDone = 'yes';
  int _sleepHours = 7;
  int _painLevel = 0;
  int _fatigueLevel = 0;
  int _headacheLevel = 0;
  String _visionIssue = 'no';
  String _dizziness = 'no';
  String _appetite = 'Normal';
  
  bool _isSubmitting = false;

  Future<void> _submitCheckin() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() => _isSubmitting = true);

    final provider = Provider.of<PatientProvider>(context, listen: false);
    final patientId = provider.currentPatient?.patientId ?? '';

    final checkinData = {
      'mood_score': _moodScore,
      'exercise_done': _exerciseDone,
      'sleep_hours': _sleepHours,
      'pain_level': _painLevel,
      'fatigue_level': _fatigueLevel,
      'headache_level': _headacheLevel,
      'vision_issue': _visionIssue,
      'dizziness': _dizziness,
      'appetite': _appetite,
    };

    final result = await ApiService.submitCheckin(
      patientId: patientId,
      checkinData: checkinData,
    );

    setState(() => _isSubmitting = false);

    if (mounted) {
      if (result['success'] == true) {
        provider.loadDashboard();
        _showResultDialog(
          result['risk_score'] ?? 0,
          result['alert_flag'] ?? 0,
          result['message'] ?? 'Check-in submitted successfully',
        );
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(result['message'] ?? 'Submission failed'),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }

  void _showResultDialog(int riskScore, int alertFlag, String message) {
    Color dialogColor;
    IconData dialogIcon;
    String title;

    if (alertFlag == 2) {
      dialogColor = Colors.red;
      dialogIcon = Icons.warning;
      title = 'Critical Alert';
    } else if (alertFlag == 1) {
      dialogColor = Colors.orange;
      dialogIcon = Icons.info;
      title = 'Warning';
    } else {
      dialogColor = Colors.green;
      dialogIcon = Icons.check_circle;
      title = 'All Good';
    }

    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: Row(
          children: [
            Icon(dialogIcon, color: dialogColor, size: 30),
            const SizedBox(width: 12),
            Text(title, style: TextStyle(color: dialogColor)),
          ],
        ),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(message, style: const TextStyle(fontSize: 16)),
            const SizedBox(height: 16),
            Text(
              'Risk Score: $riskScore/100',
              style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.bold,
                color: dialogColor,
              ),
            ),
            if (alertFlag > 0) ...[
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: dialogColor.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Text(
                  alertFlag == 2
                      ? 'Your doctor has been notified and will contact you soon.'
                      : 'Please monitor your symptoms closely.',
                  style: const TextStyle(fontSize: 14),
                ),
              ),
            ],
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('OK'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final patient = Provider.of<PatientProvider>(context).currentPatient;
    final isBrainTumor = patient?.cancerType.toLowerCase().contains('brain') ?? false;

    return Scaffold(
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Form(
          key: _formKey,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  gradient: const LinearGradient(
                    colors: [Color(0xFF667EEA), Color(0xFF764BA2)],
                  ),
                  borderRadius: BorderRadius.circular(16),
                ),
                child: const Row(
                  children: [
                    Icon(Icons.favorite, color: Colors.white, size: 30),
                    SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Daily Health Check-in',
                            style: TextStyle(
                              color: Colors.white,
                              fontSize: 20,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                          Text(
                            'How are you feeling today?',
                            style: TextStyle(color: Colors.white70),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 24),

              _buildSectionTitle('General Health'),
              _buildSlider('Mood Score', _moodScore, (value) {
                setState(() => _moodScore = value.toInt());
              }, 1, 10, 'Bad', 'Excellent'),
              
              _buildDropdown(
                'Exercise Today?',
                _exerciseDone,
                ['yes', 'no'],
                (value) => setState(() => _exerciseDone = value!),
              ),

              _buildSlider('Sleep Hours', _sleepHours, (value) {
                setState(() => _sleepHours = value.toInt());
              }, 0, 12, '0h', '12h'),

              _buildSlider('Pain Level', _painLevel, (value) {
                setState(() => _painLevel = value.toInt());
              }, 0, 10, 'None', 'Severe'),

              _buildSlider('Fatigue Level', _fatigueLevel, (value) {
                setState(() => _fatigueLevel = value.toInt());
              }, 0, 10, 'None', 'Extreme'),

              _buildDropdown(
                'Appetite',
                _appetite,
                ['Normal', 'Low', 'High', 'None'],
                (value) => setState(() => _appetite = value!),
              ),

              if (isBrainTumor) ...[
                const SizedBox(height: 24),
                _buildSectionTitle('Brain-Specific Symptoms'),
                
                _buildSlider('Headache Level', _headacheLevel, (value) {
                  setState(() => _headacheLevel = value.toInt());
                }, 0, 10, 'None', 'Severe'),

                _buildDropdown(
                  'Vision Issues?',
                  _visionIssue,
                  ['no', 'yes'],
                  (value) => setState(() => _visionIssue = value!),
                ),

                _buildDropdown(
                  'Dizziness?',
                  _dizziness,
                  ['no', 'yes'],
                  (value) => setState(() => _dizziness = value!),
                ),
              ],

              const SizedBox(height: 32),

              SizedBox(
                width: double.infinity,
                height: 56,
                child: ElevatedButton(
                  onPressed: _isSubmitting ? null : _submitCheckin,
                  style: ElevatedButton.styleFrom(
                    backgroundColor: const Color(0xFF667EEA),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                  ),
                  child: _isSubmitting
                      ? const CircularProgressIndicator(color: Colors.white)
                      : const Text(
                          'Submit Check-in',
                          style: TextStyle(
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                            color: Colors.white,
                          ),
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

  Widget _buildSlider(
    String label,
    int value,
    ValueChanged<double> onChanged,
    int min,
    int max,
    String minLabel,
    String maxLabel,
  ) {
    return Card(
      elevation: 2,
      margin: const EdgeInsets.only(bottom: 16),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(label, style: const TextStyle(fontWeight: FontWeight.w600)),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
                  decoration: BoxDecoration(
                    color: const Color(0xFF667EEA).withOpacity(0.1),
                    borderRadius: BorderRadius.circular(20),
                  ),
                  child: Text(
                    value.toString(),
                    style: const TextStyle(
                      fontWeight: FontWeight.bold,
                      color: Color(0xFF667EEA),
                    ),
                  ),
                ),
              ],
            ),
            Slider(
              value: value.toDouble(),
              min: min.toDouble(),
              max: max.toDouble(),
              divisions: max - min,
              activeColor: const Color(0xFF667EEA),
              onChanged: onChanged,
            ),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(minLabel, style: const TextStyle(fontSize: 12, color: Colors.grey)),
                Text(maxLabel, style: const TextStyle(fontSize: 12, color: Colors.grey)),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildDropdown(
    String label,
    String value,
    List<String> items,
    ValueChanged<String?> onChanged,
  ) {
    return Card(
      elevation: 2,
      margin: const EdgeInsets.only(bottom: 16),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(label, style: const TextStyle(fontWeight: FontWeight.w600)),
            const SizedBox(height: 8),
            DropdownButtonFormField<String>(
              value: value,
              decoration: InputDecoration(
                border: OutlineInputBorder(borderRadius: BorderRadius.circular(8)),
                contentPadding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
              ),
              items: items.map((item) {
                return DropdownMenuItem(value: item, child: Text(item));
              }).toList(),
              onChanged: onChanged,
            ),
          ],
        ),
      ),
    );
  }
}