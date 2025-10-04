import 'package:flutter/material.dart';
import 'api_service.dart';

class CheckInScreen extends StatefulWidget {
  final String patientId;
  CheckInScreen({required this.patientId});

  @override
  _CheckInScreenState createState() => _CheckInScreenState();
}

class _CheckInScreenState extends State<CheckInScreen> {
  double painLevel = 0;
  double fatigue = 0;
  int sleepHours = 6;
  bool exercise = false;
  bool loading = false;

  Future<void> submitCheckin() async {
    setState(() => loading = true);
    final result = await ApiService.postCheckin(
      widget.patientId,
      moodScore: 5,
      exerciseDone: exercise ? "yes" : "no",
      sleepHours: sleepHours,
      painLevel: painLevel.toInt(),
      fatigueLevel: fatigue.toInt(),
    );
    setState(() => loading = false);

    showDialog(
      context: context,
      builder: (_) => AlertDialog(
        title: Text("AI Feedback"),
        content: Text(result["message"]),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: Text("OK"))
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text("Daily Check-In")),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            Text("Pain Level"),
            Slider(value: painLevel, min: 0, max: 10, divisions: 10, label: "$painLevel",
              onChanged: (val) => setState(() => painLevel = val)),
            Text("Fatigue Level"),
            Slider(value: fatigue, min: 0, max: 10, divisions: 10, label: "$fatigue",
              onChanged: (val) => setState(() => fatigue = val)),
            DropdownButton<int>(
              value: sleepHours,
              items: [4, 6, 8].map((h) => DropdownMenuItem(value: h, child: Text("$h hours"))).toList(),
              onChanged: (val) => setState(() => sleepHours = val!),
            ),
            Row(
              children: [
                Checkbox(value: exercise, onChanged: (val) => setState(() => exercise = val!)),
                Text("Did exercise today?")
              ],
            ),
            SizedBox(height: 20),
            loading
                ? CircularProgressIndicator()
                : ElevatedButton(onPressed: submitCheckin, child: Text("Submit Check-In"))
          ],
        ),
      ),
    );
  }
}
