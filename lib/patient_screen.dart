// about_patient_screen.dart
import 'package:flutter/material.dart';
import 'api_service.dart';

class AboutPatientScreen extends StatefulWidget {
  final String patientId;
  AboutPatientScreen({required this.patientId});

  @override
  _AboutPatientScreenState createState() => _AboutPatientScreenState();
}

class _AboutPatientScreenState extends State<AboutPatientScreen> {
  Map<String, dynamic>? data;

  @override
  void initState() {
    super.initState();
    _fetchData();
  }

  Future<void> _fetchData() async {
    final response = await ApiService.getDashboard(widget.patientId);
    setState(() => data = response['patient']);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text("About Patient"), backgroundColor: Colors.teal),
      body: data == null
          ? Center(child: CircularProgressIndicator())
          : Padding(
              padding: EdgeInsets.all(20),
              child: Card(
                elevation: 4,
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                child: Padding(
                  padding: EdgeInsets.all(20),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text("Name: ${data!['name']}", style: TextStyle(fontSize: 18)),
                      Text("Gender: ${data!['gender']}"),
                      Text("Age: ${data!['age']}"),
                      Text("Cancer Type: ${data!['cancer_type']}"),
                      Text("Stage: ${data!['cancer_stage']}"),
                      Text("Speciality: ${data!['speciality']}"),
                    ],
                  ),
                ),
              ),
            ),
    );
  }
}
