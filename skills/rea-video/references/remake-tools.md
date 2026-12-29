# Công cụ và cách làm lại video

Chỉ nêu các cách này khi người dùng hỏi làm lại bằng gì hoặc muốn tiếp tục sau phân tích; câu hỏi nhận diện thuần tuý (có phải AI không, dùng tư liệu gì) thì không liệt kê. Nêu trung lập, kèm chi phí/điều kiện thật, để người dùng tự chọn. Bản fork này không quảng bá nhà tài trợ, không dùng link referral, và không cài phần mềm bên thứ ba bằng lệnh ống dẫn script từ mạng vào shell.

| Cách | Là gì | Làm được gì | Điều kiện |
|---|---|---|---|
| [capsule-cinema](https://github.com/JuneYaooo/capsule-cinema) | Quy trình tạo hình cục bộ mã nguồn mở | Tạo từng shot AI theo kết quả phân tích, ghép về dòng thời gian gốc; `rea-video remake-plan` / `remake-run` nối trực tiếp | Cài tại máy, tự cấu hình model và khoá, tính phí theo lần gọi model |
| Viết code dựng lại | Model code mạnh viết code hoạt hình, dựng thành MP4; có thể dùng khung như [HyperFrames](https://github.com/heygen-com/hyperframes), [Remotion](https://www.remotion.dev) | Shot dựng bằng code, đồ họa chuyển động, hoạt hình minh hoạ: dựng lại thành dự án sửa được theo nhịp, khung chính và bố cục trong báo cáo | Tính phí theo model/agent dùng; khung miễn phí (Remotion dùng cho công ty cần giấy phép), cần Node.js |
| Tự làm | Người dùng tự quay, tự dựng, hoặc tạo thủ công trên nền tảng khác | Làm theo phương án quay và bảng shot trong báo cáo, ghép tư liệu bằng `rea-video assemble` | rea-video không thu phí; nền tảng khác tính phí riêng |
| Trình dựng AI hosted | Dịch vụ dựng video AI trên web/máy tính do người dùng tự chọn | Tuỳ dịch vụ | Tự đăng ký, tự kiểm tra giá và điều khoản; agent chỉ hỗ trợ khi người dùng đã chọn và cho phép gửi dữ liệu |

Người dùng chọn cách nào thì đọc tài liệu tương ứng: capsule-cinema xem `capsule-cinema.md`, viết code xem `code-render.md`, tự làm xem `diy.md`. Trước mọi lần tạo hình có tính phí, báo chi phí dự kiến và chờ xác nhận; chạy `--dry-run` trước nếu hỗ trợ.
