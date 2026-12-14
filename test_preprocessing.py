from services.preprocessing import preprocess_text

print("=" * 60)
print("PENGUJIAN TEXT PREPROCESSING")
print("=" * 60)

# Input komentar
komentar = input("\nMasukkan komentar: ")

hasil = preprocess_text(komentar)

print("\n1. Komentar Asli:")
print(hasil["original"])

print("\n2. Case Folding:")
print(hasil["case_folding"])

print("\n3. Noise Removal:")
print(hasil["noise_removal"])

print("\n4. Tokenization:")
print(hasil["tokenization"])

print("\n5. Normalization:")
print(hasil["normalization"])

print("\n6. Stopword Removal:")
print(hasil["stopword_removal"])

print("\n7. Stemming:")
print(hasil["stemming"])

print("\n" + "=" * 60)
print("HASIL AKHIR TEXT PREPROCESSING")
print("=" * 60)

print(hasil["final_text"])

print("\n[BERHASIL] Text Preprocessing selesai.")