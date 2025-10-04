// dashboard_screen.dart
import 'package:flutter/material.dart';
import 'patient_screen.dart';
import 'upload_prescription_screen.dart';
import 'api_service.dart';

class DashboardScreen extends StatefulWidget {
  final String patientId;
  DashboardScreen({required this.patientId});

  @override
  _DashboardScreenState createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  int painLevel = 0;
  int fatigueLevel = 0;
  int sleepHours = 7;
  String exerciseDone = "yes";
  String message = "";

  Future<void> _submitCheckin() async {
    final data = await ApiService.postCheckin(
      widget.patientId,
      moodScore: 5,
      exerciseDone: exerciseDone,
      sleepHours: sleepHours,
      painLevel: painLevel,
      fatigueLevel: fatigueLevel,
    );
    setState(() => message = data['message']);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text("OncoSense Dashboard"),
        backgroundColor: Colors.teal,
      ),
      drawer: Drawer(
        child: Container(
          color: Colors.white,
          child: ListView(
            padding: EdgeInsets.zero,
            children: [
              DrawerHeader(
                decoration: BoxDecoration(
                  gradient: LinearGradient(colors: [Colors.teal, Colors.greenAccent]),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Icon(Icons.person, size: 60, color: Colors.white),
                    SizedBox(height: 8),
                    Text("Patient Menu",
                        style: TextStyle(color: Colors.white, fontSize: 18)),
                  ],
                ),
              ),
              ListTile(
                leading: Icon(Icons.info, color: Colors.teal),
                title: Text("About Patient"),
                onTap: () {
                  Navigator.push(context,
                      MaterialPageRoute(builder: (_) => AboutPatientScreen(patientId: widget.patientId)));
                },
              ),
              ListTile(
                leading: Icon(Icons.upload_file, color: Colors.teal),
                title: Text("Upload Prescription"),
                onTap: () {
                  Navigator.push(context,
                      MaterialPageRoute(builder: (_) => UploadPrescriptionScreen(patientId: widget.patientId)));
                },
              ),
              ListTile(
                leading: Icon(Icons.logout, color: Colors.redAccent),
                title: Text("Logout"),
                onTap: () => Navigator.popUntil(context, (r) => r.isFirst),
              ),
            ],
          ),
        ),
      ),
      body: Container(
        decoration: BoxDecoration(
          gradient: LinearGradient(
              colors: [Colors.teal.shade50, Colors.teal.shade100],
              begin: Alignment.topCenter,
              end: Alignment.bottomCenter),
        ),
        child: ListView(
          padding: EdgeInsets.all(20),
          children: [
            Text("Hello 👋, let's do your 30-sec check-in",
                style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
            SizedBox(height: 20),

            _buildSlider("Pain Level", painLevel, 0, 10, (v) => setState(() => painLevel = v)),
            _buildSlider("Fatigue Level", fatigueLevel, 0, 10, (v) => setState(() => fatigueLevel = v)),
            _buildSlider("Sleep Hours", sleepHours, 0, 10, (v) => setState(() => sleepHours = v)),

            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text("Did you exercise today?", style: TextStyle(fontSize: 16)),
                Switch(
                  value: exerciseDone == "yes",
                  onChanged: (v) => setState(() => exerciseDone = v ? "yes" : "no"),
                  activeColor: Colors.teal,
                ),
              ],
            ),

            SizedBox(height: 20),
            ElevatedButton(
              onPressed: _submitCheckin,
              style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.teal,
                  padding: EdgeInsets.symmetric(vertical: 14),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10))),
              child: Text("Submit Check-In", style: TextStyle(fontSize: 18)),
            ),
            SizedBox(height: 20),
            if (message.isNotEmpty)
              Card(
                color: Colors.teal.shade50,
                child: Padding(
                  padding: const EdgeInsets.all(16.0),
                  child: Text(message, style: TextStyle(fontSize: 16)),
                ),
              ),
          ],
        ),
      ),
    );
  }

  Widget _buildSlider(String label, int value, int min, int max, ValueChanged<int> onChanged) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text("$label: $value", style: TextStyle(fontSize: 16)),
        Slider(
          value: value.toDouble(),
          min: min.toDouble(),
          max: max.toDouble(),
          divisions: max,
          activeColor: Colors.teal,
          onChanged: (v) => onChanged(v.toInt()),
        ),
        SizedBox(height: 10),
      ],
    );
  }
}
