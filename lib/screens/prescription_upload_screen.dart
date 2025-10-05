import 'dart:io';
import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:provider/provider.dart';
import '../providers/patient_provider.dart';
import '../services/api_service.dart';

class PrescriptionUploadScreen extends StatefulWidget {
  const PrescriptionUploadScreen({super.key});

  @override
  State<PrescriptionUploadScreen> createState() => _PrescriptionUploadScreenState();
}

class _PrescriptionUploadScreenState extends State<PrescriptionUploadScreen> {
  File? _selectedFile;
  bool _isUploading = false;
  List<String>? _detectedMedicines;
  String? _analysisMessage;
  bool get isVisualCancer {
    final cancer = Provider.of<PatientProvider>(context, listen: false)
            .currentPatient
            ?.cancerType
            .toLowerCase() ??
        '';
    return cancer.contains('skin') ||
        cancer.contains('mouth') ||
        cancer.contains('breast') ||
        cancer.contains('lymphoma');
  }

  Future<void> _pickFile() async {
    try {
      FilePickerResult? result = await FilePicker.platform.pickFiles(
        type: FileType.image,
      );
      if (result != null && result.files.single.path != null) {
        setState(() {
          _selectedFile = File(result.files.single.path!);
          _detectedMedicines = null;
          _analysisMessage = null;
        });
      }
    } catch (e) {
      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text('File error: $e')));
    }
  }

  Future<void> _upload() async {
    if (_selectedFile == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please select a file first')),
      );
      return;
    }

    setState(() => _isUploading = true);

    final provider = Provider.of<PatientProvider>(context, listen: false);
    final patientId = provider.currentPatient?.patientId ?? '';

    final result = await ApiService.uploadPrescription(
      patientId: patientId,
      imageFile: _selectedFile!,
    );

    setState(() => _isUploading = false);

    if (result['success'] == true) {
      setState(() {
        _detectedMedicines = List<String>.from(result['detected_medicines'] ?? []);
        _analysisMessage = result['ai_feedback'] ?? "Analysis complete";
      });
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Upload processed successfully'),
          backgroundColor: Colors.green,
        ),
      );
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(result['message'] ?? 'Upload failed'),
          backgroundColor: Colors.red,
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(isVisualCancer
            ? "Upload Cancer Image"
            : "Upload Prescription"),
        centerTitle: true,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            if (_selectedFile != null)
              Image.file(_selectedFile!, height: 250, fit: BoxFit.cover),
            const SizedBox(height: 16),
            ElevatedButton.icon(
              icon: const Icon(Icons.file_upload),
              label: Text(isVisualCancer
                  ? "Select Cancer Image"
                  : "Select Prescription File"),
              onPressed: _pickFile,
              style: ElevatedButton.styleFrom(
                backgroundColor: const Color(0xFF667EEA),
                minimumSize: const Size(double.infinity, 50),
              ),
            ),
            const SizedBox(height: 16),
            ElevatedButton.icon(
              icon: const Icon(Icons.cloud_done),
              label: Text(_isUploading
                  ? "Processing..."
                  : "Upload & Analyze"),
              onPressed: _isUploading ? null : _upload,
              style: ElevatedButton.styleFrom(
                backgroundColor: const Color(0xFF764BA2),
                minimumSize: const Size(double.infinity, 50),
              ),
            ),
            const SizedBox(height: 24),
            if (_detectedMedicines != null)
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const Text("Detected Medicines:",
                          style: TextStyle(
                              fontWeight: FontWeight.bold, fontSize: 16)),
                      ..._detectedMedicines!
                          .map((m) => Text("• $m"))
                          .toList(),
                    ],
                  ),
                ),
              ),
            if (_analysisMessage != null)
              Card(
                color: Colors.blue.shade50,
                margin: const EdgeInsets.only(top: 16),
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Text(
                    "🧠 AI Analysis: $_analysisMessage",
                    style: const TextStyle(
                        fontStyle: FontStyle.italic, color: Colors.black87),
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }
}
