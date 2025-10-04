class Patient {
  final String patientId;
  final String name;
  final String gender;
  final int age;
  final String cancerType;
  final String cancerStage;
  final String speciality;

  Patient({
    required this.patientId,
    required this.name,
    required this.gender,
    required this.age,
    required this.cancerType,
    required this.cancerStage,
    required this.speciality,
  });

  factory Patient.fromJson(Map<String, dynamic> json) {
    return Patient(
      patientId: json['patient_id']?.toString() ?? "",
      name: json['name']?.toString() ?? "Unknown",
      gender: json['gender']?.toString() ?? "Unknown",
      age: json['age'] == null ? 0 : int.tryParse(json['age'].toString()) ?? 0,
      cancerType: json['cancer_type']?.toString() ?? "N/A",
      cancerStage: json['cancer_stage']?.toString() ?? "N/A",
      speciality: json['speciality']?.toString() ?? "N/A",
    );
  }
}
