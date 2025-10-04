import 'package:flutter/material.dart';
import 'api_service.dart';

class DashboardScreen extends StatefulWidget {
  final String patientId;
  DashboardScreen({required this.patientId});

  @override
  _DashboardScreenState createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  Map<String, dynamic>? dashboardData;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _fetchDashboard();
  }

  Future<void> _fetchDashboard() async {
    try {
      final data = await ApiService.getDashboard(widget.patientId);
      setState(() {
        dashboardData = data;
        _loading = false;
      });
    } catch (e) {
      setState(() {
        dashboardData = {"error": e.toString()};
        _loading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) return Scaffold(body: Center(child: CircularProgressIndicator()));

    if (dashboardData == null || dashboardData!["success"] == false) {
      return Scaffold(
        appBar: AppBar(title: Text("Dashboard")),
        body: Center(child: Text("⚠️ ${dashboardData?["message"] ?? "Error"}")),
      );
    }

    final patient = dashboardData!["patient"];
    final risk = dashboardData!["ai_risk"];
    final lastCheckin = dashboardData!["last_checkin"];

    return Scaffold(
      appBar: AppBar(title: Text("Patient Dashboard")),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: ListView(
          children: [
            Text("👤 ${patient["name"]} (${patient["patient_id"]})", style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
            Text("🎗️ Cancer: ${patient["cancer_type"]} (${patient["cancer_stage"]})"),
            Text("👨‍⚕️ Speciality: ${patient["speciality"]}"),
            SizedBox(height: 20),

            // 🔹 AI RISK
            Card(
              color: risk["risk_level"] == "High" ? Colors.red[100] :
                     risk["risk_level"] == "Medium" ? Colors.orange[100] : Colors.green[100],
              child: ListTile(
                title: Text("AI Risk Level: ${risk["risk_level"]}", style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                subtitle: Text("Reason: ${risk["reason"]}"),
              ),
            ),
            SizedBox(height: 20),

            // 🔹 Last Check-in
            if (lastCheckin != null) ...[
              Text("📅 Last Daily Check-in", style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
              Text("Pain Level: ${lastCheckin["pain_level"]}"),
              Text("Fatigue Level: ${lastCheckin["fatigue_level"]}"),
              Text("Appetite: ${lastCheckin["appetite"]}"),
              Text("Sleep Hours: ${lastCheckin["sleep_hours"]}"),
              Text("Exercise: ${lastCheckin["exercise_done"]}"),
            ] else
              Text("No check-in data yet."),
          ],
        ),
      ),
    );
  }
}
